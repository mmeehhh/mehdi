# -*- coding: utf-8 -*-
import os
import sys
import sqlite3
import hashlib
from datetime import datetime, date
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from ttkthemes import ThemedTk
from tkcalendar import DateEntry
import jdatetime
import pandas as pd
import shutil
from tkcalendar import Calendar, DateEntry




class JalaliCalendar(ttk.Frame):
    def __init__(self, parent, on_date_select=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.on_date_select = on_date_select
        self.current_date = jdatetime.date.today()
        self.selected_date = None
        self.create_widgets()
        self.update_calendar()

    def create_widgets(self):
        # نوار کنترل (ماه و سال)
        control_frame = ttk.Frame(self)
        control_frame.pack(pady=5)

        self.prev_month_btn = ttk.Button(control_frame, text="◀", width=3,
                                         command=self.prev_month)
        self.prev_month_btn.pack(side='left', padx=5)

        self.month_year_label = ttk.Label(control_frame, text="", font=("B Nazanin", 11, "bold"))
        self.month_year_label.pack(side='left', padx=10)

        self.next_month_btn = ttk.Button(control_frame, text="▶", width=3,
                                         command=self.next_month)
        self.next_month_btn.pack(side='left', padx=5)

        # جدول تقویم
        self.calendar_frame = ttk.Frame(self)
        self.calendar_frame.pack(pady=5)

        # ایجاد هدر روزهای هفته
        days = ["ش", "ی", "د", "س", "چ", "پ", "ج"]
        for i, day in enumerate(days):
            label = ttk.Label(self.calendar_frame, text=day, width=4,
                              font=("B Nazanin", 10, "bold"), anchor='center')
            label.grid(row=0, column=i, padx=2, pady=2)

    def update_calendar(self):
        # پاک کردن تقویم قبلی
        for widget in self.calendar_frame.grid_slaves():
            if int(widget.grid_info()["row"]) > 0:
                widget.destroy()

        # به روزرسانی برچسب ماه و سال
        month_names = [
            "فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
            "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"
        ]
        self.month_year_label.config(
            text=f"{month_names[self.current_date.month - 1]} {self.current_date.year}"
        )

        # محاسبه اولین روز ماه
        first_day = jdatetime.date(self.current_date.year, self.current_date.month, 1)
        start_weekday = first_day.weekday()  # 0=شنبه, 1=یکشنبه, ..., 6=جمعه

        # ایجاد روزهای ماه
        row, col = 1, start_weekday
        days_in_month = jdatetime.j_days_in_month[self.current_date.month - 1]
        if self.current_date.month == 12 and jdatetime.isleap(self.current_date.year):
            days_in_month += 1
        for day in range(1, days_in_month+1):
            try:
                current_day = jdatetime.date(self.current_date.year, self.current_date.month, day)
                btn = ttk.Button(self.calendar_frame, text=str(day), width=3,
                                 command=lambda d=current_day: self.select_date(d))
                btn.grid(row=row, column=col, padx=2, pady=2)

                # برجسته کردن روز امروز
                if current_day == jdatetime.date.today():
                    btn.configure(style='Accent.TButton')

                col += 1
                if col > 6:
                    col = 0
                    row += 1
            except (jdatetime.jDateError, ValueError):
                break

    def prev_month(self):
        if self.current_date.month == 1:
            self.current_date = jdatetime.date(self.current_date.year - 1, 12, 1)
        else:
            self.current_date = jdatetime.date(self.current_date.year, self.current_date.month - 1, 1)
        self.update_calendar()

    def next_month(self):
        if self.current_date.month == 12:
            self.current_date = jdatetime.date(self.current_date.year + 1, 1, 1)
        else:
            self.current_date = jdatetime.date(self.current_date.year, self.current_date.month + 1, 1)
        self.update_calendar()

    def select_date(self, date):
        self.selected_date = date
        if self.on_date_select:
            self.on_date_select(date)

    def get_date(self):
        return self.selected_date


class JalaliDatePicker(ttk.Frame):
    def __init__(self, parent, default_date=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.date_var = tk.StringVar()
        self.entry = ttk.Entry(self, textvariable=self.date_var, width=12,
                               font=("B Nazanin", 11))
        self.entry.pack(side="left", padx=2)

        self.btn = ttk.Button(self, text="📅", command=self.open_calendar, width=3)
        self.btn.pack(side="left")

        if default_date:
            self.set_date(default_date)

    def set_date(self, date_obj):
        try:
            if date_obj is None:
                # اگر تاریخ None بود، از امروز استفاده کن
                today = jdatetime.date.today()
                self.date_var.set(today.strftime("%Y/%m/%d"))
                return

            if isinstance(date_obj, str):
                # اگر رشته است، ابتدا به تاریخ میلادی تبدیل کن
                date_obj = datetime.strptime(date_obj, "%Y-%m-%d").date()

            if isinstance(date_obj, (datetime, date)):
                # تبدیل تاریخ میلادی به شمسی
                jalali = jdatetime.date.fromgregorian(date=date_obj)
                self.date_var.set(jalali.strftime("%Y/%m/%d"))
            elif isinstance(date_obj, jdatetime.date):
                # اگر قبلاً شمسی است
                self.date_var.set(date_obj.strftime("%Y/%m/%d"))
        except Exception as e:
            # در صورت خطا، تاریخ امروز را تنظیم کن
            today = jdatetime.date.today()
            self.date_var.set(today.strftime("%Y/%m/%d"))

    def get_date(self):
        try:
            jalali_str = self.date_var.get().strip()
            if not jalali_str:
                return None
            # تبدیل رشته "YYYY/MM/DD" به jdatetime.date
            parts = jalali_str.split("/")
            if len(parts) != 3:
                return None
            year, month, day = map(int, parts)
            jalali = jdatetime.date(year, month, day)
            return jalali.togregorian()  # تاریخ میلادی برای ذخیره در دیتابیس
        except Exception as e:
            print("Error in get_date:", e)
            return None

    def open_calendar(self):
        top = tk.Toplevel(self)
        top.title("انتخاب تاریخ شمسی")
        top.geometry("350x350")
        top.resizable(False, False)

        def on_date_select(date):
            self.set_date(date)
            top.destroy()

        calendar = JalaliCalendar(top, on_date_select=on_date_select)
        calendar.pack(padx=10, pady=10)

# ---------- Helpers ----------
def app_path():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    else:
        return os.path.dirname(os.path.abspath(__file__))


def hash_password(password: str, salt: str = "") -> str:
    """Hash password with optional salt (e.g., username)."""
    s = (password + salt).encode('utf-8')
    return hashlib.sha256(s).hexdigest()


def verify_password(password: str, hashed: str, salt: str = "") -> bool:
    return hash_password(password, salt) == hashed


# ---------- Main App ----------
class AttendanceSystem:
    # ------------------------------------------------------------------
    # helper : calculate duration (in hours) between two HH:MM strings
    # ------------------------------------------------------------------
    def calc_hours(self, t_start: str, t_end: str) -> float:
        """return difference in hours (float). 00:00 strings expected."""
        if not t_start or not t_end:
            return 0.0
        try:
            t1 = datetime.strptime(t_start, "%H:%M")
            t2 = datetime.strptime(t_end, "%H:%M")
            delta = t2 - t1
            return delta.total_seconds() / 3600
        except ValueError:
            return 0.0

    def __init__(self, root):
        self.root = root
        self.root.title("سیستم حضور و غیاب")
        self.root.withdraw()  # ← مخفی بمونه تا بعداً نشونش بدیم

        self.setup_styles()
        db_path = os.path.join(app_path(), "attendance.db")
        self.conn = sqlite3.connect(db_path)
        self.c = self.conn.cursor()
        self.current_user = None
        self.create_db()
        self.ensure_default_admin()

        # ساخت پنجره لاگین (Toplevel) به جای وابسته به root
        self.show_login_window()

    def setup_styles(self):
        style = ttk.Style()
        try:
            style.theme_use('clam')  # یا هر تم دلخواه دیگر
        except:
            style.theme_use('clam')

        # تنظیم فونت B Nazanin
        font_name = "B Nazanin"
        self.font = (font_name, 11)
        self.title_font = (font_name, 13, 'bold')
        self.button_font = (font_name, 11, 'bold')

        # تنظیم استایل دکمه‌ها
        style.configure('TButton',
                        font=self.button_font,
                        padding=8,
                        relief="flat",
                        background="#2E8B57",
                        foreground="white")
        style.map('TButton',
                  background=[('active', '#3cb371'), ('disabled', '#a9a9a9')])

        # تنظیم استایل Treeview
        style.configure('Treeview',
                        font=self.font,
                        rowheight=30,
                        background="#f9f9f9",
                        foreground="#333")
        style.configure('Treeview.Heading',
                        font=(font_name, 11, 'bold'),
                        background="#4CAF50",
                        foreground="white")

        # تنظیم استایل فریم‌ها
        style.configure('TLabelframe.Label',
                        font=self.title_font,
                        foreground="#004d40")
        style = ttk.Style()
        style.configure('TButton', foreground='black', font=("B Nazanin", 11))
        style.configure('Accent.TButton', foreground='black', font=("B Nazanin", 11, 'bold'))

    def apply_jalali_to_dateentry(self, de: DateEntry):
        """
        نمایش همیشگی تاریخ شمسی در DateEntry
        """

        def _show_jalali():
            try:
                g = de.get_date()
                if g is None or g.year < 1900:
                    g = datetime.today()
                j = jdatetime.date.fromgregorian(date=g)
                de.delete(0, tk.END)
                de.insert(0, j.strftime('%Y/%m/%d'))
            except Exception:
                pass

        _show_jalali()
        de.bind('<<DateEntrySelected>>', lambda e: _show_jalali())

    def create_db(self):
        # employees, attendance, leaves, missions (existing) + users (new)
        self.c.execute('''CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE,
            fullname TEXT,
            position TEXT)''')

        self.c.execute('''CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER,
            entry_time TEXT,
            ready_time TEXT,
            exit_time TEXT,
            date TEXT,
            FOREIGN KEY(employee_id) REFERENCES employees(id))''')

        self.c.execute('''CREATE TABLE IF NOT EXISTS leaves (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER,
            date TEXT,
            type TEXT,
            hours REAL,
            FOREIGN KEY(employee_id) REFERENCES employees(id))''')

        self.c.execute('''CREATE TABLE IF NOT EXISTS missions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER,
            date TEXT,
            location TEXT,
            description TEXT,
            FOREIGN KEY(employee_id) REFERENCES employees(id))''')

        # users table: username unique, password hashed, role ('admin' or 'user'), optional employee_id
        self.c.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            role TEXT,
            employee_id INTEGER,
            FOREIGN KEY(employee_id) REFERENCES employees(id)
        )''')

        # commit
        self.conn.commit()

    def ensure_default_admin(self):
        # create admin/admin123 if not exists
        self.c.execute("SELECT id FROM users WHERE username='admin'")
        if not self.c.fetchone():
            default_pass = hash_password("admin123", "admin")
            self.c.execute("INSERT INTO users (username, password, role, employee_id) VALUES (?, ?, ?, ?)",
                           ("admin", default_pass, "admin", None))
            self.conn.commit()

    # --------------------- Login ---------------------
    def show_login_window(self):
        self.login_win = tk.Toplevel()
        self.login_win.title("ورود به سیستم")
        self.login_win.geometry("400x260")
        self.login_win.resizable(False, False)
        self.login_win.transient()  # روی دسکتاپ ظاهر شود
        self.login_win.grab_set()

        # --------- بقیه اجزای فرم لاگین (همان کدهای قبلی) ----------
        login = self.login_win
        title_lbl = tk.Label(login, text="سیستم حضور و غیاب", font=("B Nazanin", 16, "bold"))
        title_lbl.pack(pady=(20, 10))

        form_frame = ttk.Frame(login, padding=20)
        form_frame.pack(pady=10, padx=10, fill="x")

        ttk.Label(form_frame, text="نام کاربری:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        username_entry = ttk.Entry(form_frame, font=("B Nazanin", 11))
        username_entry.grid(row=0, column=1, sticky="ew")

        ttk.Label(form_frame, text="رمز عبور:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        password_entry = ttk.Entry(form_frame, font=("B Nazanin", 11), show="*")
        password_entry.grid(row=1, column=1, sticky="ew")

        form_frame.columnconfigure(1, weight=1)

        # دکمه‌ها
        btn_frame = ttk.Frame(login)
        btn_frame.pack(pady=10)

        ttk.Button(btn_frame, text="ورود", command=lambda: self.try_login(username_entry, password_entry)).pack(
            side='right', padx=10)
        ttk.Button(btn_frame, text="خروج", command=self.exit_app).pack(side='right', padx=10)

        username_entry.focus_set()
        login.bind('<Return>', lambda e: self.try_login(username_entry, password_entry))

    def try_login(self, user_entry, pass_entry):
        username = user_entry.get().strip()
        password = pass_entry.get().strip()
        if not username or not password:
            messagebox.showerror("خطا", "نام کاربری و رمز عبور را وارد کنید.", parent=self.login_win)
            return

        self.c.execute("SELECT id, password, role, employee_id FROM users WHERE username=?", (username,))
        row = self.c.fetchone()
        if not row or not verify_password(password, row[1], username):
            messagebox.showerror("خطا", "نام کاربری یا رمز عبور اشتباه است.", parent=self.login_win)
            return

        # ورود موفق
        self.current_user = {'id': row[0], 'username': username, 'role': row[2], 'employee_id': row[3]}
        self.login_win.destroy()  # بستن پنجره لاگین
        self.root.deiconify()  # نمایش پنجره اصلی
        self.root.geometry("1400x850")
        self.setup_ui()  # ساخت تب‌ها و ویجت‌ها

    def exit_app(self):
        try:
            self.conn.close()
        except:
            pass
        self.root.destroy()
    # --------------------- UI Setup ---------------------
    def setup_ui(self):
        top_bar = ttk.Frame(self.root)
        top_bar.pack(side='top', fill='x', padx=10, pady=5)

        exit_btn = ttk.Button(top_bar, text="خروج", style='Accent.TButton',
                              command=self.logout)
        exit_btn.pack(side='right', padx=6)
        # notebook and tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)

        # If admin, add employee management and user management tabs
        if self.current_user and self.current_user.get('role') == 'admin':
            self.employee_frame = ttk.Frame(self.notebook)
            self.notebook.add(self.employee_frame, text='مدیریت پرسنل')
            self.setup_employee_tab()

            self.user_mgmt_frame = ttk.Frame(self.notebook)
            self.notebook.add(self.user_mgmt_frame, text='مدیریت کاربران')
            self.setup_user_mgmt_tab()

        # Attendance tab (available to all users)
        self.attendance_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.attendance_frame, text='ثبت ورود و خروج')
        self.setup_attendance_tab()

        # Leave & mission tab (available to all)
        self.leave_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.leave_frame, text='مرخصی و ماموریت')
        self.setup_leave_tab()

        # Reports
        self.attendance_report_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.attendance_report_frame, text='گزارش حضور و غیاب')
        self.setup_attendance_report_tab()

        self.mission_report_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.mission_report_frame, text='گزارش ماموریت')
        self.setup_mission_report_tab()

        self.leave_report_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.leave_report_frame, text='گزارش مرخصی')
        self.setup_leave_report_tab()

        # Change password tab (available to all)
        self.change_pass_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.change_pass_frame, text='تغییر رمز عبور')
        self.setup_change_password_tab()

        # load combos & lists according to role
        self.load_employee_combo()
        if hasattr(self, 'employee_tree'):
            self.load_employees()
        # for attendance/leave/mission trees if necessary we don't pre-load (user chooses)
        # but we ensure UI reflects current_user
        self.update_ui_by_role()
        if self.current_user and self.current_user.get('role') == 'admin':


            self.setup_backup_tab()  # فقط برای ادمین

    def setup_backup_tab(self):
        frame = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(frame, text="پشتیبان‌گیری و بازیابی")

        ttk.Button(frame, text="پشتیبان‌گیری دستی", command=self.backup_database, style='Accent.TButton').pack(pady=10)
        ttk.Button(frame, text="بازیابی دستی", command=self.restore_database).pack(pady=10)
        ttk.Button(frame, text="فعال‌سازی پشتیبان‌گیری خودکار", command=self.toggle_auto_backup).pack(pady=10)
        ttk.Button(frame, text="ذخیره و پاک کردن اطلاعات", command=self.export_and_clear_data).pack(pady=10)

    def backup_database(self):
        try:
            db_file = os.path.join(app_path(), "attendance.db")
            backup_dir = os.path.join(app_path(), "backups")
            os.makedirs(backup_dir, exist_ok=True)
            backup_name = f"attendance_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
            backup_path = os.path.join(backup_dir, backup_name)
            shutil.copyfile(db_file, backup_path)
            messagebox.showinfo("موفق", f"پشتیبان‌گیری با موفقیت انجام شد:\n{backup_path}")
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در پشتیبان‌گیری: {str(e)}")

    def restore_database(self):
        try:
            file_path = filedialog.askopenfilename(filetypes=[("SQLite DB", "*.db")])
            if not file_path:
                return
            db_file = os.path.join(app_path(), "attendance.db")
            shutil.copyfile(file_path, db_file)
            messagebox.showinfo("موفق", "بازیابی انجام شد. برنامه را مجدداً اجرا کنید.")
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در بازیابی: {str(e)}")

    def auto_backup(self):
        self.backup_database()
        self.auto_backup_job = self.root.after(24 * 60 * 60 * 1000, self.auto_backup)

    def toggle_auto_backup(self):
        if hasattr(self, 'auto_backup_job') and self.auto_backup_job:
            self.root.after_cancel(self.auto_backup_job)
            self.auto_backup_job = None
            messagebox.showinfo("پشتیبان‌گیری خودکار", "پشتیبان‌گیری خودکار غیرفعال شد.")
        else:
            self.auto_backup()
            messagebox.showinfo("پشتیبان‌گیری خودکار", "پشتیبان‌گیری خودکار فعال شد.")

    def export_and_clear_data(self):
        try:
            # مسیر فایل خروجی
            export_dir = os.path.join(app_path(), "exports")
            os.makedirs(export_dir, exist_ok=True)
            filename = f"data_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            file_path = os.path.join(export_dir, filename)

            with open(file_path, "w", encoding="utf-8") as f:
                f.write("==== گزارش حضور و غیاب ====\n")
                self.c.execute(
                    "SELECT e.fullname, a.date, a.entry_time, a.ready_time, a.exit_time FROM attendance a JOIN employees e ON a.employee_id = e.id ORDER BY a.date")
                for row in self.c.fetchall():
                    f.write(f"نام: {row[0]} | تاریخ: {row[1]} | ورود: {row[2]} | آماده: {row[3]} | خروج: {row[4]}\n")

                f.write("\n==== گزارش مرخصی ====\n")
                self.c.execute(
                    "SELECT e.fullname, l.date, l.type, l.hours FROM leaves l JOIN employees e ON l.employee_id = e.id ORDER BY l.date")
                for row in self.c.fetchall():
                    f.write(f"نام: {row[0]} | تاریخ: {row[1]} | نوع: {row[2]} | ساعات: {row[3]}\n")

                f.write("\n==== گزارش ماموریت ====\n")
                self.c.execute(
                    "SELECT e.fullname, m.date, m.location, m.description FROM missions m JOIN employees e ON m.employee_id = e.id ORDER BY m.date")
                for row in self.c.fetchall():
                    f.write(f"نام: {row[0]} | تاریخ: {row[1]} | محل: {row[2]} | توضیحات: {row[3]}\n")

            # پاک کردن داده‌ها بعد از ذخیره
            self.c.execute("DELETE FROM attendance")
            self.c.execute("DELETE FROM leaves")
            self.c.execute("DELETE FROM missions")
            self.conn.commit()

            messagebox.showinfo("موفق", f"اطلاعات ذخیره و پاک شد.\nمسیر فایل:\n{file_path}")
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ذخیره و پاک کردن داده‌ها: {str(e)}")

    def update_ui_by_role(self):
        # Additional control: disable editing buttons for normal users where relevant
        if self.current_user and self.current_user.get('role') != 'admin':
            # hide employee management and user mgmt tabs (already not added)
            # disable employee-related buttons if accidentally present
            if hasattr(self, 'employee_frame'):
                for child in self.employee_frame.winfo_children():
                    child.config(state='disabled')
            # In other tabs, ensure edit/delete employee operations check permissions at runtime
            pass

    def logout(self):
        """خروج کامل و بازگشت به فرم لاگین با پنجره تازه"""
        if not messagebox.askyesno("تأیید", "آیا می‌خواهید از حساب خود خارج شوید؟"):
            return
        try:
            self.conn.close()
        except Exception:
            pass

        self.root.destroy()  # بستن کامل پنجره قبلی
        new_root = tk.Tk()  # ساخت ریشه جدید
        AttendanceSystem(new_root)  # راه‌اندازی مجدد برنامه
        new_root.mainloop()  # شروع حلقه جدید
    # ---------- Utility ----------
    def to_jalali(self, date_str):
        if not date_str:
            return "تاریخ نامشخص"
        try:
            if isinstance(date_str, (datetime,)):
                gregorian_date = date_str
            else:
                gregorian_date = datetime.strptime(str(date_str), "%Y-%m-%d")
            jalali_date = jdatetime.date.fromgregorian(date=gregorian_date)
            return jalali_date.strftime("%Y/%m/%d")
        except Exception as e:
            return f"خطا در تاریخ: {date_str}"

    # ---------------- Employee Tab (admin only) ----------------
    def setup_employee_tab(self):
        form_frame = ttk.LabelFrame(self.employee_frame, text="فرم ثبت پرسنل", padding=(10, 5))
        form_frame.grid(row=0, column=0, padx=10, pady=10, sticky='nsew')

        ttk.Label(form_frame, text="کد پرسنلی:", font=self.font).grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.emp_code = ttk.Entry(form_frame, font=self.font)
        self.emp_code.grid(row=0, column=1, padx=5, pady=5, sticky='ew')

        ttk.Label(form_frame, text="نام کامل:", font=self.font).grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.emp_name = ttk.Entry(form_frame, font=self.font)
        self.emp_name.grid(row=1, column=1, padx=5, pady=5, sticky='ew')

        ttk.Label(form_frame, text="سمت:", font=self.font).grid(row=2, column=0, padx=5, pady=5, sticky='e')
        self.emp_position = ttk.Entry(form_frame, font=self.font)
        self.emp_position.grid(row=2, column=1, padx=5, pady=5, sticky='ew')

        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=10)
        ttk.Button(button_frame, text="ثبت پرسنل", command=self.add_employee, style='Accent.TButton').pack(side='right',
                                                                                                           padx=5)
        ttk.Button(button_frame, text="پاک کردن", command=self.clear_employee_form).pack(side='right', padx=5)

        list_frame = ttk.LabelFrame(self.employee_frame, text="لیست پرسنل", padding=(10, 5))
        list_frame.grid(row=1, column=0, padx=10, pady=10, sticky='nsew')

        columns = ('id', 'code', 'fullname', 'position')
        self.employee_tree = ttk.Treeview(list_frame, columns=columns, show='headings', selectmode='browse')
        self.employee_tree.heading('id', text='ID')
        self.employee_tree.heading('code', text='کد پرسنلی')
        self.employee_tree.heading('fullname', text='نام کامل')
        self.employee_tree.heading('position', text='سمت')
        self.employee_tree.column('id', width=50, anchor='center')
        self.employee_tree.column('code', width=120, anchor='center')
        self.employee_tree.column('fullname', width=250, anchor='center')
        self.employee_tree.column('position', width=200, anchor='center')

        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.employee_tree.yview)
        self.employee_tree.configure(yscrollcommand=scrollbar.set)
        self.employee_tree.grid(row=0, column=0, sticky='nsew')
        scrollbar.grid(row=0, column=1, sticky='ns')

        action_frame = ttk.Frame(self.employee_frame)
        action_frame.grid(row=2, column=0, pady=10, sticky='e')
        ttk.Button(action_frame, text="بارگذاری مجدد", command=self.load_employees).pack(side='right', padx=5)
        ttk.Button(action_frame, text="ویرایش انتخاب شده", command=self.edit_employee).pack(side='right', padx=5)
        ttk.Button(action_frame, text="حذف انتخاب شده", command=self.delete_employee).pack(side='right', padx=5)
        ttk.Button(action_frame, text="ایجاد کاربر برای پرسنل", command=self.create_user_for_selected_employee).pack(
            side='right', padx=5)

        self.employee_frame.columnconfigure(0, weight=1)
        self.employee_frame.rowconfigure(1, weight=1)
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

    # ---------------- Attendance Tab ----------------
    def setup_attendance_tab(self):
        form_frame = ttk.LabelFrame(self.attendance_frame, text="فرم ثبت حضور و غیاب", padding=(10, 5))
        form_frame.grid(row=0, column=0, padx=10, pady=10, sticky='nsew')

        ttk.Label(form_frame, text="پرسنل:", font=self.font).grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.employee_combo = ttk.Combobox(form_frame, font=self.font, state="readonly")
        self.employee_combo.grid(row=0, column=1, padx=5, pady=5, sticky='ew')

        ttk.Label(form_frame, text="تاریخ:", font=self.font).grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.attendance_date = JalaliDatePicker(form_frame)
        self.attendance_date.grid(row=1, column=1, padx=5, pady=5, sticky='ew')
        date = self.attendance_date.get_date()

        ttk.Label(form_frame, text="ساعت ورود (HH:MM):", font=self.font).grid(row=2, column=0, padx=5, pady=5,
                                                                              sticky='e')
        self.entry_time = ttk.Entry(form_frame, font=self.font)
        self.entry_time.grid(row=2, column=1, padx=5, pady=5, sticky='ew')
        self.entry_time.insert(0, "08:00")

        ttk.Label(form_frame, text="ساعت آماده (HH:MM):", font=self.font).grid(row=3, column=0, padx=5, pady=5,
                                                                               sticky='e')
        self.ready_time = ttk.Entry(form_frame, font=self.font)
        self.ready_time.grid(row=3, column=1, padx=5, pady=5, sticky='ew')
        self.ready_time.insert(0, "08:15")

        ttk.Label(form_frame, text="ساعت خروج (HH:MM):", font=self.font).grid(row=4, column=0, padx=5, pady=5,
                                                                              sticky='e')
        self.exit_time = ttk.Entry(form_frame, font=self.font)
        self.exit_time.grid(row=4, column=1, padx=5, pady=5, sticky='ew')
        self.exit_time.insert(0, "16:00")

        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=5, column=0, columnspan=2, pady=10)
        ttk.Button(button_frame, text="ثبت حضور", command=self.save_attendance, style='Accent.TButton').pack(
            side='right', padx=5)
        ttk.Button(button_frame, text="پاک کردن", command=self.clear_attendance_form).pack(side='right', padx=5)

        list_frame = ttk.LabelFrame(self.attendance_frame, text="سوابق حضور و غیاب", padding=(10, 5))
        list_frame.grid(row=1, column=0, padx=10, pady=10, sticky='nsew')

        columns = ('id', 'date', 'entry', 'ready', 'exit')
        self.attendance_tree = ttk.Treeview(list_frame, columns=columns, show='headings', selectmode='browse')
        self.attendance_tree.heading('id', text='ID')
        self.attendance_tree.heading('date', text='تاریخ')
        self.attendance_tree.heading('entry', text='ورود')
        self.attendance_tree.heading('ready', text='آماده')
        self.attendance_tree.heading('exit', text='خروج')

        self.attendance_tree.column('id', width=50, anchor='center')
        self.attendance_tree.column('date', width=120, anchor='center')  # افزایش عرض ستون تاریخ
        self.attendance_tree.column('entry', width=100, anchor='center')
        self.attendance_tree.column('ready', width=100, anchor='center')
        self.attendance_tree.column('exit', width=100, anchor='center')
        self.attendance_tree.column('entry', width=100, anchor='center')
        self.attendance_tree.column('ready', width=100, anchor='center')
        self.attendance_tree.column('exit', width=100, anchor='center')

        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.attendance_tree.yview)
        self.attendance_tree.configure(yscrollcommand=scrollbar.set)
        self.attendance_tree.grid(row=0, column=0, sticky='nsew')
        scrollbar.grid(row=0, column=1, sticky='ns')

        action_frame = ttk.Frame(self.attendance_frame)
        action_frame.grid(row=2, column=0, pady=10, sticky='e')
        ttk.Button(action_frame, text="بارگذاری سوابق", command=self.load_attendance).pack(side='right', padx=5)
        ttk.Button(action_frame, text="ویرایش انتخاب شده", command=self.edit_attendance).pack(side='right', padx=5)
        ttk.Button(action_frame, text="حذف انتخاب شده", command=self.delete_attendance).pack(side='right', padx=5)

        self.attendance_frame.columnconfigure(0, weight=1)
        self.attendance_frame.rowconfigure(1, weight=1)
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

    # ---------------- Leave & Mission Tab ----------------
    def setup_leave_tab(self):
        leave_frame = ttk.LabelFrame(self.leave_frame, text="ثبت مرخصی", padding=(10, 5))
        leave_frame.grid(row=0, column=0, padx=10, pady=10, sticky='nsew')

        ttk.Label(leave_frame, text="پرسنل:", font=self.font).grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.leave_employee_combo = ttk.Combobox(leave_frame, font=self.font, state="readonly")
        self.leave_employee_combo.grid(row=0, column=1, padx=5, pady=5, sticky='ew')

        ttk.Label(leave_frame, text="تاریخ:", font=self.font).grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.leave_date = JalaliDatePicker(leave_frame)
        self.leave_date.grid(row=1, column=1, padx=5, pady=5, sticky='ew')
        date = self.leave_date.get_date()

        ttk.Label(leave_frame, text="نوع مرخصی:", font=self.font).grid(row=2, column=0, padx=5, pady=5, sticky='e')
        self.leave_type = ttk.Combobox(leave_frame, font=self.font, values=["روزانه", "ساعتی"], state="readonly")
        self.leave_type.grid(row=2, column=1, padx=5, pady=5, sticky='ew')
        self.leave_type.current(0)

        ttk.Label(leave_frame, text="تعداد ساعت:", font=self.font).grid(row=3, column=0, padx=5, pady=5, sticky='e')
        self.leave_hours = ttk.Entry(leave_frame, font=self.font)
        self.leave_hours.grid(row=3, column=1, padx=5, pady=5, sticky='ew')
        self.leave_hours.insert(0, "8")

        button_frame = ttk.Frame(leave_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=10)
        ttk.Button(button_frame, text="ثبت مرخصی", command=self.save_leave, style='Accent.TButton').pack(side='right',
                                                                                                         padx=5)
        ttk.Button(button_frame, text="پاک کردن", command=self.clear_leave_form).pack(side='right', padx=5)

        mission_frame = ttk.LabelFrame(self.leave_frame, text="ثبت ماموریت", padding=(10, 5))
        mission_frame.grid(row=0, column=1, padx=10, pady=10, sticky='nsew')

        ttk.Label(mission_frame, text="پرسنل:", font=self.font).grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.mission_employee_combo = ttk.Combobox(mission_frame, font=self.font, state="readonly")
        self.mission_employee_combo.grid(row=0, column=1, padx=5, pady=5, sticky='ew')

        ttk.Label(mission_frame, text="تاریخ:", font=self.font).grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.mission_date = JalaliDatePicker(mission_frame)
        self.mission_date.grid(row=1, column=1, padx=5, pady=5, sticky='ew')
        date = self.attendance_date.get_date()

        ttk.Label(mission_frame, text="محل ماموریت:", font=self.font).grid(row=2, column=0, padx=5, pady=5, sticky='e')
        self.mission_location = ttk.Entry(mission_frame, font=self.font)
        self.mission_location.grid(row=2, column=1, padx=5, pady=5, sticky='ew')

        ttk.Label(mission_frame, text="توضیحات:", font=self.font).grid(row=3, column=0, padx=5, pady=5, sticky='e')
        self.mission_desc = ttk.Entry(mission_frame, font=self.font)
        self.mission_desc.grid(row=3, column=1, padx=5, pady=5, sticky='ew')

        button_frame2 = ttk.Frame(mission_frame)
        button_frame2.grid(row=4, column=0, columnspan=2, pady=10)
        ttk.Button(button_frame2, text="ثبت ماموریت", command=self.save_mission, style='Accent.TButton').pack(
            side='right', padx=5)
        ttk.Button(button_frame2, text="پاک کردن", command=self.clear_mission_form).pack(side='right', padx=5)

        # Leave and mission records
        leave_list_frame = ttk.LabelFrame(self.leave_frame, text="سوابق مرخصی", padding=(10, 5))
        leave_list_frame.grid(row=1, column=0, padx=10, pady=10, sticky='nsew')

        columns = ('id', 'date', 'type', 'hours')
        self.leave_tree = ttk.Treeview(leave_list_frame, columns=columns, show='headings', selectmode='browse')
        self.leave_tree.heading('id', text='ID')
        self.leave_tree.heading('date', text='تاریخ')
        self.leave_tree.heading('type', text='نوع')
        self.leave_tree.heading('hours', text='ساعات')
        self.leave_tree.column('id', width=50, anchor='center')
        self.leave_tree.column('date', width=120, anchor='center')
        self.leave_tree.column('type', width=100, anchor='center')
        self.leave_tree.column('hours', width=100, anchor='center')

        scrollbar = ttk.Scrollbar(leave_list_frame, orient='vertical', command=self.leave_tree.yview)
        self.leave_tree.configure(yscrollcommand=scrollbar.set)
        self.leave_tree.grid(row=0, column=0, sticky='nsew')
        scrollbar.grid(row=0, column=1, sticky='ns')

        leave_action_frame = ttk.Frame(leave_list_frame)
        leave_action_frame.grid(row=1, column=0, columnspan=2, pady=10, sticky='e')
        ttk.Button(leave_action_frame, text="بارگذاری سوابق", command=self.load_leaves).pack(side='right', padx=5)
        ttk.Button(leave_action_frame, text="ویرایش انتخاب شده", command=self.edit_leave).pack(side='right', padx=5)
        ttk.Button(leave_action_frame, text="حذف انتخاب شده", command=self.delete_leave).pack(side='right', padx=5)

        mission_list_frame = ttk.LabelFrame(self.leave_frame, text="سوابق ماموریت", padding=(10, 5))
        mission_list_frame.grid(row=1, column=1, padx=10, pady=10, sticky='nsew')

        columns = ('id', 'date', 'location', 'description')
        self.mission_tree = ttk.Treeview(mission_list_frame, columns=columns, show='headings', selectmode='browse')
        self.mission_tree.heading('id', text='ID')
        self.mission_tree.heading('date', text='تاریخ')
        self.mission_tree.heading('location', text='محل')
        self.mission_tree.heading('description', text='توضیحات')
        self.mission_tree.column('id', width=50, anchor='center')
        self.mission_tree.column('date', width=120, anchor='center')
        self.mission_tree.column('location', width=150, anchor='center')
        self.mission_tree.column('description', width=250, anchor='center')

        scrollbar = ttk.Scrollbar(mission_list_frame, orient='vertical', command=self.mission_tree.yview)
        self.mission_tree.configure(yscrollcommand=scrollbar.set)
        self.mission_tree.grid(row=0, column=0, sticky='nsew')
        scrollbar.grid(row=0, column=1, sticky='ns')

        mission_action_frame = ttk.Frame(mission_list_frame)
        mission_action_frame.grid(row=1, column=0, columnspan=2, pady=10, sticky='e')
        ttk.Button(mission_action_frame, text="بارگذاری سوابق", command=self.load_missions).pack(side='right', padx=5)
        ttk.Button(mission_action_frame, text="ویرایش انتخاب شده", command=self.edit_mission).pack(side='right', padx=5)
        ttk.Button(mission_action_frame, text="حذف انتخاب شده", command=self.delete_mission).pack(side='right', padx=5)

        self.leave_frame.columnconfigure(0, weight=1)
        self.leave_frame.columnconfigure(1, weight=1)
        self.leave_frame.rowconfigure(1, weight=1)
        leave_list_frame.columnconfigure(0, weight=1)
        leave_list_frame.rowconfigure(0, weight=1)
        mission_list_frame.columnconfigure(0, weight=1)
        mission_list_frame.rowconfigure(0, weight=1)

    # ---------------- Reports Tabs ----------------
    def setup_attendance_report_tab(self):
        form_frame = ttk.LabelFrame(self.attendance_report_frame, text="پارامترهای گزارش", padding=(10, 5))
        form_frame.pack(fill='x', padx=10, pady=10)

        ttk.Label(form_frame, text="پرسنل:", font=self.font).grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.att_report_employee_combo = ttk.Combobox(form_frame, font=self.font, state="readonly")
        self.att_report_employee_combo.grid(row=0, column=1, padx=5, pady=5, sticky='ew')

        ttk.Label(form_frame, text="از تاریخ:", font=self.font).grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.att_report_from_date = JalaliDatePicker(form_frame)
        self.att_report_from_date.grid(row=1, column=1, padx=5, pady=5, sticky='ew')
        date = self.attendance_date.get_date()

        ttk.Label(form_frame, text="تا تاریخ:", font=self.font).grid(row=2, column=0, padx=5, pady=5, sticky='e')
        self.att_report_to_date = JalaliDatePicker(form_frame)
        self.att_report_to_date.grid(row=2, column=1, padx=5, pady=5, sticky='ew')
        date = self.attendance_date.get_date()

        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=10)
        ttk.Button(button_frame, text="نمایش گزارش", command=self.generate_attendance_report,
                   style='Accent.TButton').pack(side='right', padx=5)
        ttk.Button(button_frame, text="پاک کردن", command=self.clear_att_report).pack(side='right', padx=5)
        ttk.Button(button_frame, text="خروجی اکسل", command=self.export_attendance_to_excel).pack(side='right', padx=5)

        list_frame = ttk.LabelFrame(self.attendance_report_frame, text="گزارش حضور و غیاب", padding=(10, 5))
        list_frame.pack(fill='both', expand=True, padx=10, pady=10)

        columns = ('date', 'entry', 'ready', 'exit', 'work_hours', 'ready_hours')
        self.att_report_tree = ttk.Treeview(list_frame, columns=columns, show='headings', selectmode='browse')
        self.att_report_tree.heading('date', text='تاریخ')
        self.att_report_tree.heading('entry', text='ورود')
        self.att_report_tree.heading('ready', text='آماده')
        self.att_report_tree.heading('exit', text='خروج')
        self.att_report_tree.heading('work_hours', text='ساعات کار')
        self.att_report_tree.heading('ready_hours', text='ساعات آماده')
        self.att_report_tree.column('date', width=100, anchor='center')
        self.att_report_tree.column('entry', width=80, anchor='center')
        self.att_report_tree.column('ready', width=80, anchor='center')
        self.att_report_tree.column('exit', width=80, anchor='center')
        self.att_report_tree.column('work_hours', width=90, anchor='center')
        self.att_report_tree.column('ready_hours', width=90, anchor='center')

        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.att_report_tree.yview)
        self.att_report_tree.configure(yscrollcommand=scrollbar.set)
        self.att_report_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        summary_frame = ttk.Frame(list_frame)
        summary_frame.pack(fill='x', pady=10)

        ttk.Label(summary_frame, text="مجموع ساعات کار:").pack(side='left', padx=5)
        self.att_total_hours = ttk.Label(summary_frame, text="0 ساعت", foreground='blue')
        self.att_total_hours.pack(side='left', padx=5)

        ttk.Label(summary_frame, text="مجموع ساعات آماده:").pack(side='left', padx=5)
        self.att_total_ready = ttk.Label(summary_frame, text="0 ساعت", foreground='green')
        self.att_total_ready.pack(side='left', padx=5)

        # ➜ the missing label
        ttk.Label(summary_frame, text="اضافه‌کاری واقعی:").pack(side='left', padx=5)
        self.att_real_overtime = ttk.Label(summary_frame, text="0 ساعت", foreground='red')
        self.att_real_overtime.pack(side='left', padx=5)

        form_frame.columnconfigure(1, weight=1)

    def setup_mission_report_tab(self):
        form_frame = ttk.LabelFrame(self.mission_report_frame, text="پارامترهای گزارش", padding=(10, 5))
        form_frame.pack(fill='x', padx=10, pady=10)

        ttk.Label(form_frame, text="پرسنل:", font=self.font).grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.mission_report_employee_combo = ttk.Combobox(form_frame, font=self.font, state="readonly")
        self.mission_report_employee_combo.grid(row=0, column=1, padx=5, pady=5, sticky='ew')

        ttk.Label(form_frame, text="از تاریخ:", font=self.font).grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.mission_report_from_date = JalaliDatePicker(form_frame)
        self.mission_report_from_date.grid(row=1, column=1, padx=5, pady=5, sticky='ew')
        date = self.attendance_date.get_date()

        ttk.Label(form_frame, text="تا تاریخ:", font=self.font).grid(row=2, column=0, padx=5, pady=5, sticky='e')
        self.mission_report_to_date = JalaliDatePicker(form_frame)
        self.mission_report_to_date.grid(row=2, column=1, padx=5, pady=5, sticky='ew')
        date = self.attendance_date.get_date()

        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=10)
        ttk.Button(button_frame, text="نمایش گزارش", command=self.generate_mission_report, style='Accent.TButton').pack(
            side='right', padx=5)
        ttk.Button(button_frame, text="خروجی اکسل", command=self.export_mission_to_excel).pack(side='right', padx=5)
        ttk.Button(button_frame, text="پاک کردن", command=self.clear_mission_report).pack(side='right', padx=5)

        list_frame = ttk.LabelFrame(self.mission_report_frame, text="گزارش ماموریت", padding=(10, 5))
        list_frame.pack(fill='both', expand=True, padx=10, pady=10)

        columns = ('date', 'location', 'description')
        self.mission_report_tree = ttk.Treeview(list_frame, columns=columns, show='headings', selectmode='browse')
        self.mission_report_tree.heading('date', text='تاریخ')
        self.mission_report_tree.heading('location', text='محل')
        self.mission_report_tree.heading('description', text='توضیحات')
        self.mission_report_tree.column('date', width=120, anchor='center')
        self.mission_report_tree.column('location', width=200, anchor='center')
        self.mission_report_tree.column('description', width=350, anchor='center')

        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.mission_report_tree.yview)
        self.mission_report_tree.configure(yscrollcommand=scrollbar.set)
        self.mission_report_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        form_frame.columnconfigure(1, weight=1)

    def setup_leave_report_tab(self):
        form_frame = ttk.LabelFrame(self.leave_report_frame, text="پارامترهای گزارش", padding=(10, 5))
        form_frame.pack(fill='x', padx=10, pady=10)

        ttk.Label(form_frame, text="پرسنل:", font=self.font).grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.leave_report_employee_combo = ttk.Combobox(form_frame, font=self.font, state="readonly")
        self.leave_report_employee_combo.grid(row=0, column=1, padx=5, pady=5, sticky='ew')

        ttk.Label(form_frame, text="از تاریخ:", font=self.font).grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.leave_report_from_date = JalaliDatePicker(form_frame)
        self.leave_report_from_date.grid(row=1, column=1, padx=5, pady=5, sticky='ew')
        date = self.attendance_date.get_date()

        ttk.Label(form_frame, text="تا تاریخ:", font=self.font).grid(row=2, column=0, padx=5, pady=5, sticky='e')
        self.leave_report_to_date = JalaliDatePicker(form_frame)
        self.leave_report_to_date.grid(row=2, column=1, padx=5, pady=5, sticky='ew')
        date = self.attendance_date.get_date()

        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=10)
        ttk.Button(button_frame, text="نمایش گزارش", command=self.generate_leave_report, style='Accent.TButton').pack(
            side='right', padx=5)
        ttk.Button(button_frame, text="خروجی اکسل", command=self.export_leave_to_excel).pack(side='right', padx=5)
        ttk.Button(button_frame, text="پاک کردن", command=self.clear_leave_report).pack(side='right', padx=5)

        list_frame = ttk.LabelFrame(self.leave_report_frame, text="گزارش مرخصی", padding=(10, 5))
        list_frame.pack(fill='both', expand=True, padx=10, pady=10)

        columns = ('date', 'type', 'hours')
        self.leave_report_tree = ttk.Treeview(list_frame, columns=columns, show='headings', selectmode='browse')
        self.leave_report_tree.heading('date', text='تاریخ')
        self.leave_report_tree.heading('type', text='نوع')
        self.leave_report_tree.heading('hours', text='ساعات')
        self.leave_report_tree.column('date', width=120, anchor='center')
        self.leave_report_tree.column('type', width=150, anchor='center')
        self.leave_report_tree.column('hours', width=100, anchor='center')

        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.leave_report_tree.yview)
        self.leave_report_tree.configure(yscrollcommand=scrollbar.set)
        self.leave_report_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        summary_frame = ttk.Frame(list_frame)
        summary_frame.pack(fill='x', pady=10)
        ttk.Label(summary_frame, text="مجموع ساعات مرخصی:", font=self.font).pack(side='left', padx=5)
        self.leave_summary = ttk.Label(summary_frame, text="0 ساعت", font=self.font, foreground='blue')
        self.leave_summary.pack(side='left', padx=5)

        form_frame.columnconfigure(1, weight=1)

    # ---------------- Change Password Tab ----------------
    def setup_change_password_tab(self):
        frame = ttk.Frame(self.change_pass_frame, padding=10)
        frame.pack(fill='x', padx=10, pady=10)

        ttk.Label(frame, text=f"کاربر فعلی: {self.current_user.get('username')}", font=self.font).grid(row=0, column=0,
                                                                                                       columnspan=2,
                                                                                                       sticky='w',
                                                                                                       pady=(0, 10))

        ttk.Label(frame, text="رمز فعلی:", font=self.font).grid(row=1, column=0, sticky='e', padx=5, pady=5)
        self.current_pass_entry = ttk.Entry(frame, font=self.font, show='*')
        self.current_pass_entry.grid(row=1, column=1, sticky='ew', padx=5, pady=5)

        ttk.Label(frame, text="رمز جدید:", font=self.font).grid(row=2, column=0, sticky='e', padx=5, pady=5)
        self.new_pass_entry = ttk.Entry(frame, font=self.font, show='*')
        self.new_pass_entry.grid(row=2, column=1, sticky='ew', padx=5, pady=5)

        ttk.Label(frame, text="تکرار رمز جدید:", font=self.font).grid(row=3, column=0, sticky='e', padx=5, pady=5)
        self.new_pass_confirm_entry = ttk.Entry(frame, font=self.font, show='*')
        self.new_pass_confirm_entry.grid(row=3, column=1, sticky='ew', padx=5, pady=5)

        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=10)
        ttk.Button(btn_frame, text="تغییر رمز", command=self.change_password, style='Accent.TButton').pack(side='right',
                                                                                                           padx=5)
        ttk.Button(btn_frame, text="پاک کردن", command=self.clear_change_pass_form).pack(side='right', padx=5)

        frame.columnconfigure(1, weight=1)

    def clear_change_pass_form(self):
        self.current_pass_entry.delete(0, 'end')
        self.new_pass_entry.delete(0, 'end')
        self.new_pass_confirm_entry.delete(0, 'end')

    def change_password(self):
        current = self.current_pass_entry.get().strip()
        new = self.new_pass_entry.get().strip()
        confirm = self.new_pass_confirm_entry.get().strip()
        username = self.current_user.get('username')
        if not (current and new and confirm):
            messagebox.showerror("خطا", "تمام فیلدها را تکمیل کنید")
            return
        if new != confirm:
            messagebox.showerror("خطا", "رمز جدید و تکرار آن یکسان نیست")
            return
        # verify current
        self.c.execute("SELECT password FROM users WHERE username=?", (username,))
        row = self.c.fetchone()
        if not row or not verify_password(current, row[0], username):
            messagebox.showerror("خطا", "رمز فعلی اشتباه است")
            return
        new_hashed = hash_password(new, username)
        self.c.execute("UPDATE users SET password=? WHERE username=?", (new_hashed, username))
        self.conn.commit()
        messagebox.showinfo("موفق", "رمز عبور با موفقیت تغییر کرد")
        self.clear_change_pass_form()

    # ---------------- User Management (admin only) ----------------
    def setup_user_mgmt_tab(self):
        # only admin will see this tab
        top_frame = ttk.LabelFrame(self.user_mgmt_frame, text="ایجاد کاربر جدید", padding=10)
        top_frame.pack(fill='x', padx=10, pady=10)

        ttk.Label(top_frame, text="نام کاربری:", font=self.font).grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.new_username = ttk.Entry(top_frame, font=self.font)
        self.new_username.grid(row=0, column=1, padx=5, pady=5, sticky='ew')

        ttk.Label(top_frame, text="رمز عبور:", font=self.font).grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.new_password = ttk.Entry(top_frame, font=self.font, show='*')
        self.new_password.grid(row=1, column=1, padx=5, pady=5, sticky='ew')

        ttk.Label(top_frame, text="نقش:", font=self.font).grid(row=2, column=0, padx=5, pady=5, sticky='e')
        self.new_role = ttk.Combobox(top_frame, font=self.font, values=['user', 'admin'], state='readonly')
        self.new_role.grid(row=2, column=1, padx=5, pady=5, sticky='ew')
        self.new_role.set('user')

        ttk.Label(top_frame, text="پرسنل مرتبط (اختیاری):", font=self.font).grid(row=3, column=0, padx=5, pady=5,
                                                                                 sticky='e')
        self.new_user_employee_combo = ttk.Combobox(top_frame, font=self.font, state='readonly')
        self.new_user_employee_combo.grid(row=3, column=1, padx=5, pady=5, sticky='ew')

        btn_frame = ttk.Frame(top_frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=10)
        ttk.Button(btn_frame, text="ایجاد کاربر", command=self.create_user, style='Accent.TButton').pack(side='right',
                                                                                                         padx=5)
        ttk.Button(btn_frame, text="پاک کردن فرم", command=self.clear_user_form).pack(side='right', padx=5)

        top_frame.columnconfigure(1, weight=1)

        # user list
        list_frame = ttk.LabelFrame(self.user_mgmt_frame, text="لیست کاربران", padding=10)
        list_frame.pack(fill='both', expand=True, padx=10, pady=10)

        columns = ('id', 'username', 'role', 'employee')
        self.user_tree = ttk.Treeview(list_frame, columns=columns, show='headings', selectmode='browse')
        self.user_tree.heading('id', text='ID')
        self.user_tree.heading('username', text='نام کاربری')
        self.user_tree.heading('role', text='نقش')
        self.user_tree.heading('employee', text='پرسنل مرتبط')
        self.user_tree.column('id', width=50, anchor='center')
        self.user_tree.column('username', width=200, anchor='center')
        self.user_tree.column('role', width=100, anchor='center')
        self.user_tree.column('employee', width=250, anchor='center')

        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.user_tree.yview)
        self.user_tree.configure(yscrollcommand=scrollbar.set)
        self.user_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        ubtn_frame = ttk.Frame(self.user_mgmt_frame)
        ubtn_frame.pack(fill='x', padx=10, pady=5)
        ttk.Button(ubtn_frame, text="بارگذاری کاربران", command=self.load_users).pack(side='right', padx=5)
        ttk.Button(ubtn_frame, text="حذف انتخاب شده", command=self.delete_selected_user).pack(side='right', padx=5)

        # populate employee combo used above
        self.load_employee_combo_for_user_creation()

    def clear_user_form(self):
        self.new_username.delete(0, 'end')
        self.new_password.delete(0, 'end')
        self.new_role.set('user')
        if hasattr(self, 'new_user_employee_combo'):
            self.new_user_employee_combo.set('')

    def create_user(self):
        username = self.new_username.get().strip()
        password = self.new_password.get().strip()
        role = self.new_role.get().strip()
        emp_text = self.new_user_employee_combo.get().strip()
        employee_id = None
        if emp_text:
            try:
                employee_id = int(emp_text.split(' - ')[0])
            except:
                employee_id = None

        if not (username and password and role):
            messagebox.showerror("خطا", "نام کاربری، رمز و نقش الزامی هستند")
            return
        hashed = hash_password(password, username)
        try:
            self.c.execute("INSERT INTO users (username, password, role, employee_id) VALUES (?, ?, ?, ?)",
                           (username, hashed, role, employee_id))
            self.conn.commit()
            messagebox.showinfo("موفق", "کاربر ایجاد شد")
            self.clear_user_form()
            self.load_users()
        except sqlite3.IntegrityError:
            messagebox.showerror("خطا", "نام کاربری تکراری است")
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ایجاد کاربر: {str(e)}")

    def load_users(self):
        try:
            for r in self.user_tree.get_children():
                self.user_tree.delete(r)
            self.c.execute('''SELECT u.id, u.username, u.role, e.fullname
                              FROM users u LEFT JOIN employees e ON u.employee_id = e.id
                              ORDER BY u.id''')
            for row in self.c.fetchall():
                self.user_tree.insert('', 'end', values=row)
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در بارگذاری کاربران: {str(e)}")

    def delete_selected_user(self):
        sel = self.user_tree.selection()
        if not sel:
            messagebox.showerror("خطا", "لطفاً یک کاربر را انتخاب کنید")
            return
        vals = self.user_tree.item(sel)['values']
        uid = vals[0]
        if messagebox.askyesno("تأیید", "آیا از حذف این کاربر مطمئن هستید؟"):
            try:
                self.c.execute("DELETE FROM users WHERE id=?", (uid,))
                self.conn.commit()
                messagebox.showinfo("موفق", "کاربر حذف شد")
                self.load_users()
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در حذف کاربر: {str(e)}")

    def load_employee_combo_for_user_creation(self):
        try:
            self.c.execute("SELECT id, fullname FROM employees ORDER BY fullname")
            rows = self.c.fetchall()
            items = [f"{r[0]} - {r[1]}" for r in rows]
            if hasattr(self, 'new_user_employee_combo'):
                self.new_user_employee_combo['values'] = [''] + items
        except Exception as e:
            # ignore
            pass

    def create_user_for_selected_employee(self):
        sel = None
        if hasattr(self, 'employee_tree'):
            sel = self.employee_tree.selection()
        if not sel:
            messagebox.showerror("خطا", "لطفاً یک پرسنل را برای ایجاد کاربر انتخاب کنید")
            return
        vals = self.employee_tree.item(sel)['values']
        emp_id = vals[0]
        fullname = vals[2]
        # ask for username & password
        username = simpledialog.askstring("نام کاربری", f"نام کاربری برای {fullname} را وارد کنید:", parent=self.root)
        if not username:
            return
        password = simpledialog.askstring("رمز عبور", f"رمز عبور برای {username} را وارد کنید:", parent=self.root,
                                          show='*')
        if not password:
            return
        hashed = hash_password(password, username)
        try:
            self.c.execute("INSERT INTO users (username, password, role, employee_id) VALUES (?, ?, ?, ?)",
                           (username, hashed, 'user', emp_id))
            self.conn.commit()
            messagebox.showinfo("موفق", "کاربر ایجاد شد")
            self.load_users()
        except sqlite3.IntegrityError:
            messagebox.showerror("خطا", "نام کاربری تکراری است")
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ایجاد کاربر: {str(e)}")

    # ---------------- Export helpers ----------------
    def export_attendance_to_excel(self):
        try:
            data = []
            columns = ['تاریخ', 'ورود', 'آماده', 'خروج', 'ساعات کار', 'ساعات آماده']
            for item in self.att_report_tree.get_children():
                values = self.att_report_tree.item(item)['values']
                data.append(values)
            if not data:
                messagebox.showwarning("هشدار", "داده‌ای برای خروجی وجود ندارد")
                return
            df = pd.DataFrame(data, columns=columns)
            file_path = filedialog.asksaveasfilename(defaultextension=".xlsx",
                                                     filetypes=[("Excel files", "*.xlsx")],
                                                     title="ذخیره گزارش حضور و غیاب")
            if file_path:
                df.to_excel(file_path, index=False)
                messagebox.showinfo("موفقیت", f"گزارش با موفقیت در\n{file_path}\nذخیره شد")
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ذخیره اکسل: {str(e)}")

    def export_mission_to_excel(self):
        try:
            data = []
            columns = ['تاریخ', 'محل', 'توضیحات']
            for item in self.mission_report_tree.get_children():
                values = self.mission_report_tree.item(item)['values']
                data.append(values)
            if not data:
                messagebox.showwarning("هشدار", "داده‌ای برای خروجی وجود ندارد")
                return
            df = pd.DataFrame(data, columns=columns)
            file_path = filedialog.asksaveasfilename(defaultextension=".xlsx",
                                                     filetypes=[("Excel files", "*.xlsx")],
                                                     title="ذخیره گزارش ماموریت")
            if file_path:
                df.to_excel(file_path, index=False)
                messagebox.showinfo("موفقیت", f"گزارش با موفقیت در\n{file_path}\nذخیره شد")
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ذخیره اکسل: {str(e)}")

    def export_leave_to_excel(self):
        try:
            data = []
            columns = ['تاریخ', 'نوع', 'ساعات']
            for item in self.leave_report_tree.get_children():
                values = self.leave_report_tree.item(item)['values']
                data.append(values)
            if not data:
                messagebox.showwarning("هشدار", "داده‌ای برای خروجی وجود ندارد")
                return
            df = pd.DataFrame(data, columns=columns)
            file_path = filedialog.asksaveasfilename(defaultextension=".xlsx",
                                                     filetypes=[("Excel files", "*.xlsx")],
                                                     title="ذخیره گزارش مرخصی")
            if file_path:
                df.to_excel(file_path, index=False)
                messagebox.showinfo("موفقیت", f"گزارش با موفقیت در\n{file_path}\nذخیره شد")
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ذخیره اکسل: {str(e)}")

    # ---------- Clear forms ----------
    def clear_employee_form(self):
        self.emp_code.delete(0, 'end')
        self.emp_name.delete(0, 'end')
        self.emp_position.delete(0, 'end')

    def clear_attendance_form(self):
        self.entry_time.delete(0, 'end');
        self.entry_time.insert(0, "08:00")
        self.ready_time.delete(0, 'end');
        self.ready_time.insert(0, "08:15")
        self.exit_time.delete(0, 'end');
        self.exit_time.insert(0, "16:00")

    def clear_leave_form(self):
        self.leave_hours.delete(0, 'end');
        self.leave_hours.insert(0, "8")

    def clear_mission_form(self):
        self.mission_location.delete(0, 'end');
        self.mission_desc.delete(0, 'end')

    def clear_att_report(self):
        for row in self.att_report_tree.get_children():
            self.att_report_tree.delete(row)
        self.att_total_hours.config(text="0 ساعت")
        self.att_total_ready.config(text="0 ساعت")

    def clear_mission_report(self):
        for row in self.mission_report_tree.get_children():
            self.mission_report_tree.delete(row)

    def clear_leave_report(self):
        for row in self.leave_report_tree.get_children():
            self.leave_report_tree.delete(row)
        self.leave_summary.config(text="0 ساعت")

    # ---------------- Employee CRUD (admin only) ----------------
    def load_employee_combo(self):
        try:
            # If admin -> all employees; if user -> only associated employee (if any)
            if self.current_user and self.current_user.get('role') == 'admin':
                self.c.execute("SELECT id, fullname FROM employees ORDER BY fullname")
                employees = self.c.fetchall()
            else:
                # user: show only their associated employee (if assigned)
                emp_id = self.current_user.get('employee_id')
                employees = []
                if emp_id:
                    self.c.execute("SELECT id, fullname FROM employees WHERE id=?", (emp_id,))
                    row = self.c.fetchone()
                    if row:
                        employees = [row]
            employee_list = [f"{row[0]} - {row[1]}" for row in employees]

            # set to combos if exist
            combos = ['employee_combo', 'leave_employee_combo', 'mission_employee_combo',
                      'att_report_employee_combo', 'mission_report_employee_combo', 'leave_report_employee_combo']
            for name in combos:
                if hasattr(self, name):
                    combo = getattr(self, name)
                    combo['values'] = employee_list
                    if employee_list:
                        combo.current(0)
                    else:
                        combo.set('')

        except Exception as e:
            messagebox.showerror("خطا", f"خطا در بارگذاری لیست پرسنل: {str(e)}")

    def load_employees(self):
        try:
            # only admin can load full list (but call guard)
            if not (self.current_user and self.current_user.get('role') == 'admin'):
                messagebox.showerror("خطا", "فقط مدیر می‌تواند لیست همه پرسنل را ببیند")
                return

            for row in self.employee_tree.get_children():
                self.employee_tree.delete(row)

            self.c.execute("SELECT id, code, fullname, position FROM employees ORDER BY id")
            for row in self.c.fetchall():
                self.employee_tree.insert('', 'end', values=row)
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در بارگذاری پرسنل: {str(e)}")

    def add_employee(self):
        # only admin
        if not (self.current_user and self.current_user.get('role') == 'admin'):
            messagebox.showerror("خطا", "فقط مدیر می‌تواند پرسنل ثبت کند")
            return
        code = self.emp_code.get().strip()
        name = self.emp_name.get().strip()
        position = self.emp_position.get().strip()
        if not (code and name):
            messagebox.showerror("خطا", "کد پرسنلی و نام اجباری هستند")
            return
        try:
            self.c.execute("INSERT INTO employees (code, fullname, position) VALUES (?, ?, ?)",
                           (code, name, position))
            self.conn.commit()
            messagebox.showinfo("موفق", "پرسنل با موفقیت ثبت شد")
            self.load_employees()
            self.load_employee_combo()
            self.load_employee_combo_for_user_creation()
            self.clear_employee_form()
        except sqlite3.IntegrityError:
            messagebox.showerror("خطا", "کد پرسنلی تکراری است")
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ثبت پرسنل: {str(e)}")

    def edit_employee(self):
        # only admin
        if not (self.current_user and self.current_user.get('role') == 'admin'):
            messagebox.showerror("خطا", "فقط مدیر می‌تواند پرسنل را ویرایش کند")
            return
        selected_item = self.employee_tree.selection()
        if not selected_item:
            messagebox.showerror("خطا", "لطفاً یک پرسنل را انتخاب کنید")
            return
        item = self.employee_tree.item(selected_item)
        emp_id = item['values'][0]
        self.c.execute("SELECT code, fullname, position FROM employees WHERE id=?", (emp_id,))
        emp_data = self.c.fetchone()
        if not emp_data:
            messagebox.showerror("خطا", "پرسنل مورد نظر یافت نشد")
            return
        edit_window = tk.Toplevel(self.root)
        edit_window.title("ویرایش پرسنل")
        edit_window.geometry("400x250")
        ttk.Label(edit_window, text="کد پرسنلی:", font=self.font).grid(row=0, column=0, padx=10, pady=10, sticky='e')
        code_entry = ttk.Entry(edit_window, font=self.font);
        code_entry.grid(row=0, column=1, padx=10, pady=10, sticky='ew');
        code_entry.insert(0, emp_data[0])
        ttk.Label(edit_window, text="نام کامل:", font=self.font).grid(row=1, column=0, padx=10, pady=10, sticky='e')
        name_entry = ttk.Entry(edit_window, font=self.font);
        name_entry.grid(row=1, column=1, padx=10, pady=10, sticky='ew');
        name_entry.insert(0, emp_data[1])
        ttk.Label(edit_window, text="سمت:", font=self.font).grid(row=2, column=0, padx=10, pady=10, sticky='e')
        position_entry = ttk.Entry(edit_window, font=self.font);
        position_entry.grid(row=2, column=1, padx=10, pady=10, sticky='ew');
        position_entry.insert(0, emp_data[2])

        def save_edits():
            new_code = code_entry.get().strip();
            new_name = name_entry.get().strip();
            new_position = position_entry.get().strip()
            if not (new_code and new_name):
                messagebox.showerror("خطا", "کد پرسنلی و نام اجباری هستند");
                return
            try:
                self.c.execute("UPDATE employees SET code=?, fullname=?, position=? WHERE id=?",
                               (new_code, new_name, new_position, emp_id))
                self.conn.commit()
                messagebox.showinfo("موفق", "اطلاعات پرسنل با موفقیت ویرایش شد")
                edit_window.destroy()
                self.load_employees()
                self.load_employee_combo()
                self.load_employee_combo_for_user_creation()
            except sqlite3.IntegrityError:
                messagebox.showerror("خطا", "کد پرسنلی تکراری است")
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در ویرایش: {str(e)}")

        btn_frame = ttk.Frame(edit_window);
        btn_frame.grid(row=3, column=0, columnspan=2, pady=20)
        ttk.Button(btn_frame, text="ذخیره تغییرات", command=save_edits, style='Accent.TButton').pack(side='right',
                                                                                                     padx=10)
        ttk.Button(btn_frame, text="انصراف", command=edit_window.destroy).pack(side='right', padx=10)
        edit_window.columnconfigure(1, weight=1)

    def delete_employee(self):
        # only admin
        if not (self.current_user and self.current_user.get('role') == 'admin'):
            messagebox.showerror("خطا", "فقط مدیر می‌تواند پرسنل را حذف کند")
            return
        selected_item = self.employee_tree.selection()
        if not selected_item:
            messagebox.showerror("خطا", "لطفاً یک پرسنل را انتخاب کنید")
            return
        item = self.employee_tree.item(selected_item)
        emp_id = item['values'][0]
        if messagebox.askyesno("تأیید", "آیا از حذف این پرسنل مطمئن هستید؟"):
            try:
                # also remove references: attendance/leaves/missions and unlink users referencing this employee
                self.c.execute("DELETE FROM attendance WHERE employee_id=?", (emp_id,))
                self.c.execute("DELETE FROM leaves WHERE employee_id=?", (emp_id,))
                self.c.execute("DELETE FROM missions WHERE employee_id=?", (emp_id,))
                self.c.execute("UPDATE users SET employee_id=NULL WHERE employee_id=?", (emp_id,))
                self.c.execute("DELETE FROM employees WHERE id=?", (emp_id,))
                self.conn.commit()
                messagebox.showinfo("موفق", "پرسنل با موفقیت حذف شد")
                self.load_employees()
                self.load_employee_combo()
                self.load_employee_combo_for_user_creation()
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در حذف پرسنل: {str(e)}")

    # ---------------- Attendance methods ----------------
    # -------------------- save_attendance --------------------
    def save_attendance(self):
        employee = self.employee_combo.get()
        if not employee:
            messagebox.showerror("خطا", "پرسنل را انتخاب کنید")
            return

        employee_id = int(employee.split(' - ')[0])
        if self.current_user.get('role') != 'admin' and self.current_user.get('employee_id') != employee_id:
            messagebox.showerror("خطا", "شما فقط می‌توانید برای خودتان ثبت کنید")
            return

        entry_time = self.entry_time.get().strip()
        ready_time = self.ready_time.get().strip()
        exit_time = self.exit_time.get().strip()

        # --- بررسی و اصلاح تاریخ ---
        date = self.attendance_date.get_date()
        if not date:  # اگر کاربر تاریخ انتخاب نکرده
            date = datetime.today().date()  # امروز میلادی ذخیره شود
        # --------------------------------

        # اعتبارسنجی فرمت ساعت‌ها
        for t, lbl in ((entry_time, "ورود"), (ready_time, "آماده"), (exit_time, "خروج")):
            if t:
                try:
                    datetime.strptime(t, "%H:%M")
                except ValueError:
                    messagebox.showerror("خطا", f"فرمت ساعت {lbl} اشتباه است (HH:MM)")
                    return
        entry_time = self.entry_time.get().strip()
        ready_time = self.ready_time.get().strip()
        exit_time = self.exit_time.get().strip()

        # اگر هر دو صفر یا خالی باشند، محدودیت نداریم
        zero_or_empty = ("00:00", "0:0", "", "0")
        if entry_time in zero_or_empty and exit_time in zero_or_empty:
            pass  # نیازی به چک نیست
        else:
            try:
                t_entry = datetime.strptime(entry_time, "%H:%M").time()
                t_exit = datetime.strptime(exit_time, "%H:%M").time()
                if t_exit <= t_entry:
                    messagebox.showerror("خطا", "ساعت خروج باید بعد از ساعت ورود باشد.")
                    return
            except ValueError:
                messagebox.showerror("خطا", "فرمت ساعت‌ها صحیح نیست (باید HH:MM باشد).")
                return
        self.c.execute(
            "SELECT 1 FROM leaves WHERE employee_id=? AND date=? AND type='روزانه'",
            (employee_id, date)
        )
        if self.c.fetchone():
            messagebox.showerror(
                "خطا",
                "در این تاریخ مرخصی روزانه ثبت شده است؛ امکان ثبت ساعت حضور و غیاب وجود ندارد."
            )
            return
        # ----- جلوگیری از ثبت مجدد در همان تاریخ -----
        self.c.execute(
            "SELECT 1 FROM attendance WHERE employee_id=? AND date=?",
            (employee_id, date)
        )
        if self.c.fetchone():
            messagebox.showerror(
                "خطا",
                "برای این تاریخ قبلاً ساعت کاری ثبت شده است."
            )
            return
        # ---------------------------------------------
        try:
            self.c.execute(
                "INSERT INTO attendance (employee_id, entry_time, ready_time, exit_time, date) "
                "VALUES (?, ?, ?, ?, ?)",
                (employee_id, entry_time, ready_time, exit_time, date))
            self.conn.commit()
            messagebox.showinfo("موفقیت", "حضور ثبت شد")
            self.load_attendance()  # به‌روزرسانی جدول
        except Exception as e:
            messagebox.showerror("خطا", f"ثبت حضور ناموفق:\n{str(e)}")

    # -------------------- load_attendance --------------------
    def load_attendance(self):
        try:
            sel = self.employee_combo.get()
            if not sel:
                messagebox.showerror("خطا", "لطفاً یک پرسنل انتخاب کنید")
                return
            emp_id = int(sel.split(" - ")[0])

            for r in self.attendance_tree.get_children():
                self.attendance_tree.delete(r)

            self.c.execute(
                "SELECT id, date, entry_time, ready_time, exit_time "
                "FROM attendance WHERE employee_id=? ORDER BY date",
                (emp_id,)
            )
            for row in self.c.fetchall():
                self.attendance_tree.insert(
                    '', 'end',
                    values=(row[0], self.to_jalali(row[1]), row[2], row[3], row[4])
                )
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در بارگذاری حضور: {str(e)}")
    def edit_attendance(self):
        selected_item = self.attendance_tree.selection()
        if not selected_item:
            messagebox.showerror("خطا", "لطفاً یک رکورد را انتخاب کنید")
            return

        item = self.attendance_tree.item(selected_item)
        att_id = item['values'][0]

        # permission check
        self.c.execute("SELECT employee_id, entry_time, ready_time, exit_time, date FROM attendance WHERE id=?",
                       (att_id,))
        att_data = self.c.fetchone()

        if not att_data:
            messagebox.showerror("خطا", "رکورد مورد نظر یافت نشد")
            return

        rec_employee_id = att_data[0]
        if self.current_user.get('role') != 'admin' and self.current_user.get('employee_id') != rec_employee_id:
            messagebox.showerror("خطا", "شما مجوز ویرایش این رکورد را ندارید")
            return

        # open edit window
        edit_window = tk.Toplevel(self.root)
        edit_window.title("ویرایش حضور و غیاب")
        edit_window.geometry("400x300")

        ttk.Label(edit_window, text="ساعت ورود (HH:MM):", font=self.font).grid(row=0, column=0, padx=10, pady=10,
                                                                               sticky='e')
        entry_entry = ttk.Entry(edit_window, font=self.font);
        entry_entry.grid(row=0, column=1, padx=10, pady=10, sticky='ew');
        entry_entry.insert(0, att_data[1] or "08:00")

        ttk.Label(edit_window, text="ساعت آماده (HH:MM):", font=self.font).grid(row=1, column=0, padx=10, pady=10,
                                                                                sticky='e')
        ready_entry = ttk.Entry(edit_window, font=self.font);
        ready_entry.grid(row=1, column=1, padx=10, pady=10, sticky='ew');
        ready_entry.insert(0, att_data[2] or "08:15")

        ttk.Label(edit_window, text="ساعت خروج (HH:MM):", font=self.font).grid(row=2, column=0, padx=10, pady=10,
                                                                               sticky='e')
        exit_entry = ttk.Entry(edit_window, font=self.font);
        exit_entry.grid(row=2, column=1, padx=10, pady=10, sticky='ew');
        exit_entry.insert(0, att_data[3] or "16:00")

        ttk.Label(edit_window, text="تاریخ:", font=self.font).grid(row=3, column=0, padx=10, pady=10, sticky='e')
        date_picker = JalaliDatePicker(edit_window)
        date_picker.grid(row=3, column=1, padx=10, pady=10, sticky='ew')

        # تبدیل رشته تاریخ به تاریخ میلادی و سپس تنظیم در date picker
        try:
            if att_data[4] is not None:  # بررسی که تاریخ None نباشد
                # فرض می‌کنیم تاریخ در دیتابیس به صورت YYYY-MM-DD ذخیره شده
                date_from_db = datetime.strptime(str(att_data[4]), "%Y-%m-%d").date()
                date_picker.set_date(date_from_db)
            else:
                # اگر تاریخ None بود، از تاریخ امروز استفاده کن
                date_picker.set_date(datetime.today())
        except (ValueError, TypeError) as e:
            # اگر فرمت تاریخ متفاوت بود یا خطایی رخ داد، از تاریخ امروز استفاده کن
            date_picker.set_date(datetime.today())

        def save_edits():
            new_entry = entry_entry.get().strip();
            new_ready = ready_entry.get().strip();
            new_exit = exit_entry.get().strip();
            new_date = date_picker.get_date()  # این تاریخ میلادی برمی‌گرداند

            try:
                datetime.strptime(new_entry, "%H:%M")
                datetime.strptime(new_ready, "%H:%M")
                datetime.strptime(new_exit, "%H:%M")
            except ValueError:
                messagebox.showerror("خطا", "فرمت زمان صحیح نیست (مثال: 08:30)");
                return
            new_date = date_picker.get_date()
            if not new_date:
                messagebox.showerror("خطا", "لطفاً تاریخ معتبر وارد کنید.")
                return

            self.c.execute(
                "SELECT 1 FROM leaves WHERE employee_id=? AND date=? AND type='روزانه'",
                (rec_employee_id, new_date)
            )
            if self.c.fetchone():
                messagebox.showerror(
                    "خطا",
                    "در این تاریخ مرخصی روزانه ثبت شده است؛ امکان ویرایش ساعت حضور وجود ندارد."
                )
                return
            try:
                self.c.execute("UPDATE attendance SET entry_time=?, ready_time=?, exit_time=?, date=? WHERE id=?",
                               (new_entry, new_ready, new_exit, new_date, att_id))
                self.conn.commit()
                messagebox.showinfo("موفق", "اطلاعات حضور با موفقیت ویرایش شد")
                edit_window.destroy()
                self.load_attendance()
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در ویرایش: {str(e)}")

        btn_frame = ttk.Frame(edit_window);
        btn_frame.grid(row=4, column=0, columnspan=2, pady=20)

        ttk.Button(btn_frame, text="ذخیره تغییرات", command=save_edits, style='Accent.TButton').pack(side='right',
                                                                                                     padx=10)
        ttk.Button(btn_frame, text="انصراف", command=edit_window.destroy).pack(side='right', padx=10)

        edit_window.columnconfigure(1, weight=1)

    def delete_attendance(self):
        selected_item = self.attendance_tree.selection()
        if not selected_item:
            messagebox.showerror("خطا", "لطفاً یک رکورد را انتخاب کنید")
            return
        item = self.attendance_tree.item(selected_item)
        att_id = item['values'][0]
        # permission check
        self.c.execute("SELECT employee_id FROM attendance WHERE id=?", (att_id,))
        row = self.c.fetchone()
        if not row:
            messagebox.showerror("خطا", "رکورد مورد نظر یافت نشد");
            return
        rec_employee_id = row[0]
        if self.current_user.get('role') != 'admin' and self.current_user.get('employee_id') != rec_employee_id:
            messagebox.showerror("خطا", "شما مجوز حذف این رکورد را ندارید");
            return
        if messagebox.askyesno("تأیید", "آیا از حذف این رکورد مطمئن هستید؟"):
            try:
                self.c.execute("DELETE FROM attendance WHERE id=?", (att_id,))
                self.conn.commit()
                messagebox.showinfo("موفق", "رکورد با موفقیت حذف شد")
                self.load_attendance()
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در حذف رکورد: {str(e)}")

    # ---------------- Leave methods ----------------
    def save_leave(self):
        try:
            sel = self.leave_employee_combo.get()
            if not sel:
                messagebox.showerror("خطا", "لطفاً یک پرسنل انتخاب کنید")
                return
            emp_id = int(sel.split(" - ")[0])

            date_obj = self.leave_date.get_date()
            if not date_obj:
                messagebox.showerror("خطا", "لطفاً تاریخ معتبر وارد کنید")
                return
            if date_obj:
                self.c.execute(
                    "SELECT 1 FROM attendance WHERE employee_id=? AND date=?",
                    (emp_id, date_obj.strftime("%Y-%m-%d"))
                )
                if self.c.fetchone():
                    messagebox.showerror(
                        "خطا",
                        "در این تاریخ قبلاً ساعت ورود و خروج ثبت شده است؛ "
                        "امکان ثبت مرخصی وجود ندارد."
                    )
                    return
            leave_type = self.leave_type.get()
            hours = float(self.leave_hours.get() or 0)

            # ذخیره تاریخ به صورت YYYY-MM-DD
            date_str = date_obj.strftime("%Y-%m-%d")

            self.c.execute(
                "INSERT INTO leaves (employee_id, date, type, hours) VALUES (?, ?, ?, ?)",
                (emp_id, date_str, leave_type, hours)
            )
            self.conn.commit()
            messagebox.showinfo("موفق", "مرخصی ثبت شد")
            self.load_leaves()
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ثبت مرخصی: {str(e)}")

    def load_leaves(self):
        try:
            sel = self.leave_employee_combo.get()
            if not sel:
                messagebox.showerror("خطا", "لطفاً یک پرسنل انتخاب کنید")
                return
            emp_id = int(sel.split(" - ")[0])

            for r in self.leave_tree.get_children():
                self.leave_tree.delete(r)

            self.c.execute(
                "SELECT id, date, type, hours FROM leaves "
                "WHERE employee_id=? ORDER BY date",
                (emp_id,)
            )
            for row in self.c.fetchall():
                self.leave_tree.insert(
                    '', 'end',
                    values=(row[0], self.to_jalali(row[1]), row[2], row[3])
                )
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در بارگذاری مرخصی: {str(e)}")

    def edit_leave(self):
        sel = self.leave_tree.selection()
        if not sel:
            messagebox.showerror("خطا", "لطفاً یک رکورد مرخصی انتخاب کنید")
            return

        vals = self.leave_tree.item(sel)['values']
        leave_id = vals[0]

        self.c.execute("SELECT id, date, type, hours FROM leaves WHERE id=?", (leave_id,))
        leave_data = self.c.fetchone()
        if not leave_data:
            messagebox.showerror("خطا", "اطلاعات مرخصی یافت نشد")
            return

        # تاریخ
        date_from_db = None
        if leave_data[1]:
            try:
                date_from_db = datetime.strptime(str(leave_data[1]), "%Y-%m-%d").date()
            except Exception:
                date_from_db = None  # اگر فرمت درست نبود

        # پنجره ویرایش
        edit_window = tk.Toplevel(self.root)
        edit_window.title("ویرایش مرخصی")
        edit_window.geometry("400x250")

        # تاریخ
        ttk.Label(edit_window, text="تاریخ:", font=self.font).grid(row=0, column=0, padx=10, pady=10, sticky="e")
        date_picker = JalaliDatePicker(edit_window, default_date=date_from_db)
        date_picker.grid(row=0, column=1, padx=10, pady=10, sticky="w")

        # نوع مرخصی
        ttk.Label(edit_window, text="نوع:", font=self.font).grid(row=1, column=0, padx=10, pady=10, sticky="e")
        type_combo = ttk.Combobox(edit_window, font=self.font, values=["روزانه", "ساعتی"], state="readonly")
        type_combo.grid(row=1, column=1, padx=10, pady=10, sticky="w")
        if leave_data[2]:
            type_combo.set(leave_data[2])

        # ساعات
        ttk.Label(edit_window, text="ساعات:", font=self.font).grid(row=2, column=0, padx=10, pady=10, sticky="e")
        hours_entry = ttk.Entry(edit_window, font=self.font)
        hours_entry.grid(row=2, column=1, padx=10, pady=10, sticky="w")
        hours_entry.insert(0, str(leave_data[3] or ""))

        def save_changes():
            new_date = date_picker.get_date()
            if not new_date:
                messagebox.showerror("خطا", "لطفاً تاریخ معتبر وارد کنید")
                return

            new_type = type_combo.get().strip()
            new_hours = float(hours_entry.get() or 0)

            self.c.execute(
                "UPDATE leaves SET date=?, type=?, hours=? WHERE id=?",
                (new_date.strftime("%Y-%m-%d"), new_type, new_hours, leave_id)
            )
            self.conn.commit()
            messagebox.showinfo("موفق", "مرخصی ویرایش شد")
            self.load_leaves()
            edit_window.destroy()

        ttk.Button(edit_window, text="ذخیره", command=save_changes).grid(row=3, column=1, pady=15, sticky="e")

    def delete_leave(self):
        selected_item = self.leave_tree.selection()
        if not selected_item:
            messagebox.showerror("خطا", "لطفاً یک رکورد را انتخاب کنید");
            return
        item = self.leave_tree.item(selected_item)
        leave_id = item['values'][0]
        self.c.execute("SELECT employee_id FROM leaves WHERE id=?", (leave_id,))
        row = self.c.fetchone()
        if not row:
            messagebox.showerror("خطا", "رکورد مورد نظر یافت نشد");
            return
        rec_employee_id = row[0]
        if self.current_user.get('role') != 'admin' and self.current_user.get('employee_id') != rec_employee_id:
            messagebox.showerror("خطا", "شما مجوز حذف این رکورد را ندارید");
            return
        if messagebox.askyesno("تأیید", "آیا از حذف این رکورد مطمئن هستید؟"):
            try:
                self.c.execute("DELETE FROM leaves WHERE id=?", (leave_id,))
                self.conn.commit()
                messagebox.showinfo("موفق", "رکورد با موفقیت حذف شد")
                self.load_leaves()
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در حذف رکورد: {str(e)}")

    # ---------------- Mission methods ----------------
    def save_mission(self):
        employee = self.mission_employee_combo.get()
        if not employee:
            messagebox.showerror("خطا", "پرسنل را انتخاب کنید");
            return
        employee_id = int(employee.split(' - ')[0])
        if self.current_user.get('role') != 'admin' and self.current_user.get('employee_id') != employee_id:
            messagebox.showerror("خطا", "شما فقط می‌توانید برای خودتان ثبت کنید");
            return
        date = self.mission_date.get_date()
        location = self.mission_location.get().strip()
        description = self.mission_desc.get().strip()
        if not location:
            messagebox.showerror("خطا", "محل ماموریت را وارد کنید");
            return
        try:
            self.c.execute("INSERT INTO missions (employee_id, date, location, description) VALUES (?, ?, ?, ?)",
                           (employee_id, date, location, description))
            self.conn.commit()
            messagebox.showinfo("موفق", "ماموریت ثبت شد")
            self.clear_mission_form()
            self.load_missions()
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ثبت ماموریت: {str(e)}")

    def load_missions(self):
        try:
            sel = self.mission_employee_combo.get()
            if not sel:
                messagebox.showerror("خطا", "لطفاً یک پرسنل انتخاب کنید")
                return
            emp_id = int(sel.split(" - ")[0])

            for r in self.mission_tree.get_children():
                self.mission_tree.delete(r)

            self.c.execute(
                "SELECT id, date, location, description FROM missions "
                "WHERE employee_id=? ORDER BY date",
                (emp_id,)
            )
            for row in self.c.fetchall():
                self.mission_tree.insert(
                    '', 'end',
                    values=(row[0], self.to_jalali(row[1]), row[2], row[3])
                )
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در بارگذاری مأموریت: {str(e)}")

    def edit_mission(self):
        sel = self.mission_tree.selection()
        if not sel:
            messagebox.showerror("خطا", "لطفاً یک مأموریت را انتخاب کنید")
            return

        vals = self.mission_tree.item(sel)['values']
        mission_id = vals[0]

        self.c.execute("SELECT id, date, location, description FROM missions WHERE id=?", (mission_id,))
        mission_data = self.c.fetchone()
        if not mission_data:
            messagebox.showerror("خطا", "اطلاعات مأموریت یافت نشد")
            return

        # تاریخ را از دیتابیس بگیریم (میلادی) و تبدیل کنیم
        date_from_db = None
        if mission_data[1]:
            try:
                date_from_db = datetime.strptime(mission_data[1], "%Y-%m-%d").date()
            except Exception:
                date_from_db = None

        # پنجره ویرایش
        edit_window = tk.Toplevel(self.root)
        edit_window.title("ویرایش مأموریت")
        edit_window.geometry("450x300")

        # تاریخ (شمسی با JalaliDatePicker)
        ttk.Label(edit_window, text="تاریخ:", font=self.font).grid(row=0, column=0, padx=10, pady=10, sticky="e")
        date_picker = JalaliDatePicker(edit_window, default_date=date_from_db)
        date_picker.grid(row=0, column=1, padx=10, pady=10, sticky="w")

        # محل مأموریت
        ttk.Label(edit_window, text="محل:", font=self.font).grid(row=1, column=0, padx=10, pady=10, sticky="e")
        location_entry = ttk.Entry(edit_window, font=self.font)
        location_entry.grid(row=1, column=1, padx=10, pady=10, sticky="w")
        location_entry.insert(0, mission_data[2] or "")

        # توضیحات
        ttk.Label(edit_window, text="توضیحات:", font=self.font).grid(row=2, column=0, padx=10, pady=10, sticky="e")
        desc_entry = ttk.Entry(edit_window, font=self.font, width=30)
        desc_entry.grid(row=2, column=1, padx=10, pady=10, sticky="w")
        desc_entry.insert(0, mission_data[3] or "")

        def save_changes():
            new_date = date_picker.get_date()
            if not new_date:
                messagebox.showerror("خطا", "لطفاً تاریخ معتبر وارد کنید")
                return

            new_location = location_entry.get().strip()
            new_desc = desc_entry.get().strip()

            # ذخیره تاریخ به صورت رشته میلادی YYYY-MM-DD
            date_str = new_date.strftime("%Y-%m-%d")

            self.c.execute(
                "UPDATE missions SET date=?, location=?, description=? WHERE id=?",
                (date_str, new_location, new_desc, mission_id)
            )
            self.conn.commit()
            messagebox.showinfo("موفق", "مأموریت ویرایش شد")
            self.load_missions()
            edit_window.destroy()

        ttk.Button(edit_window, text="ذخیره تغییرات", command=save_changes).grid(row=3, column=1, pady=20, sticky="e")

    def delete_mission(self):
        selected_item = self.mission_tree.selection()
        if not selected_item:
            messagebox.showerror("خطا", "لطفاً یک رکورد را انتخاب کنید");
            return
        item = self.mission_tree.item(selected_item)
        mission_id = item['values'][0]
        self.c.execute("SELECT employee_id FROM missions WHERE id=?", (mission_id,))
        row = self.c.fetchone()
        if not row:
            messagebox.showerror("خطا", "رکورد مورد نظر یافت نشد");
            return
        rec_employee_id = row[0]
        if self.current_user.get('role') != 'admin' and self.current_user.get('employee_id') != rec_employee_id:
            messagebox.showerror("خطا", "شما مجوز حذف این رکورد را ندارید");
            return
        if messagebox.askyesno("تأیید", "آیا از حذف این رکورد مطمئن هستید؟"):
            try:
                self.c.execute("DELETE FROM missions WHERE id=?", (mission_id,))
                self.conn.commit()
                messagebox.showinfo("موفق", "رکورد با موفقیت حذف شد")
                self.load_missions()
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در حذف رکورد: {str(e)}")

    # ---------------- Reports generation ----------------
    def generate_attendance_report(self):
        try:
            sel = self.att_report_employee_combo.get()
            if not sel:
                messagebox.showerror("خطا", "لطفاً پرسنل را انتخاب کنید.")
                return
            emp_id = int(sel.split(" - ")[0])

            from_date = self.att_report_from_date.get_date()
            to_date = self.att_report_to_date.get_date()
            if not (from_date and to_date):
                messagebox.showerror("خطا", "بازه تاریخی را مشخص کنید.")
                return

            # خالی کردن جدول قبلی
            for item in self.att_report_tree.get_children():
                self.att_report_tree.delete(item)

            # ۱) درج رکوردهای حضور و غیاب
            self.c.execute(
                "SELECT date, entry_time, ready_time, exit_time "
                "FROM attendance "
                "WHERE employee_id=? AND date BETWEEN ? AND ? "
                "ORDER BY date",
                (emp_id, from_date, to_date)
            )
            rows = self.c.fetchall()

            for date, entry, ready, exit in rows:
                work_h = self.calc_hours(entry, exit)

                self.att_report_tree.insert(
                    '', 'end',
                    values=(
                        self.to_jalali(date), entry, ready, exit,
                        f"{work_h:.2f}",  # ستون ساعات کار
                        ready  # ستون ساعات آماده (همان مقدار آماده)
                    )
                )

            # ۲) افزودن مرخصی‌های روزانه به عنوان یک ردیف مجزا
            self.c.execute(
                "SELECT date, hours FROM leaves "
                "WHERE employee_id=? AND date BETWEEN ? AND ? AND type='روزانه' "
                "ORDER BY date",
                (emp_id, from_date, to_date)
            )
            for l_date, l_hours in self.c.fetchall():
                self.att_report_tree.insert(
                    '', 'end',
                    values=(
                        self.to_jalali(l_date), '', '', '',
                        f"{l_hours:.2f}",  # به عنوان ساعات کار
                        ''  # ساعات آماده خالی
                    )
                )

            # ۳) محاسبه مجموع‌ها از داخل TreeView
            total_work = 0.0
            total_ready = 0.0
            for item in self.att_report_tree.get_children():
                vals = self.att_report_tree.item(item)['values']
                try:
                    total_work += float(vals[4])  # ستون ساعات کار
                except (ValueError, TypeError):
                    pass
                total_ready = 0.0
                for item in self.att_report_tree.get_children():
                    try:
                        time_str = self.att_report_tree.item(item)['values'][5]  # ستون 5
                        if time_str:  # اگر خالی نبود
                            h, m = map(int, time_str.split(':'))
                            total_ready += h + m / 60.0
                    except (ValueError, IndexError, AttributeError):
                        pass

            # ۴) نمایش مجموع‌ها
            self.att_total_hours.config(text=f"{total_work:.2f} ساعت")
            self.att_total_ready.config(text=f"{total_ready:.2f} ساعت")

            # ۵) اضافه‌کاری واقعی
            real_ot = max(total_work + total_ready - 192, 0)
            self.att_real_overtime.config(text=f"{real_ot:.2f} ساعت")

        except Exception as e:
            messagebox.showerror("خطا", f"خطا در تولید گزارش:\n{str(e)}")

    def generate_mission_report(self):
        try:
            sel = self.mission_report_employee_combo.get()
            if not sel:
                messagebox.showerror("خطا", "لطفاً پرسنل را انتخاب کنید")
                return
            emp_id = int(sel.split(" - ")[0])

            from_date = self.mission_report_from_date.get_date()
            to_date = self.mission_report_to_date.get_date()
            if not (from_date and to_date):
                messagebox.showerror("خطا", "بازه تاریخ نامعتبر است")
                return

            for r in self.mission_report_tree.get_children():
                self.mission_report_tree.delete(r)

            self.c.execute(
                "SELECT date, location, description FROM missions "
                "WHERE employee_id=? AND date BETWEEN ? AND ? "
                "ORDER BY date",
                (emp_id, from_date, to_date)
            )
            for row in self.c.fetchall():
                self.mission_report_tree.insert(
                    '', 'end',
                    values=(self.to_jalali(row[0]), row[1], row[2])
                )
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در تولید گزارش مأموریت: {str(e)}")

    def generate_leave_report(self):
        try:
            sel = self.leave_report_employee_combo.get()
            if not sel:
                messagebox.showerror("خطا", "لطفاً پرسنل را انتخاب کنید")
                return
            emp_id = int(sel.split(" - ")[0])

            from_date = self.leave_report_from_date.get_date()
            to_date = self.leave_report_to_date.get_date()
            if not (from_date and to_date):
                messagebox.showerror("خطا", "بازه تاریخ نامعتبر است")
                return

            for r in self.leave_report_tree.get_children():
                self.leave_report_tree.delete(r)

            self.c.execute(
                "SELECT date, type, hours FROM leaves "
                "WHERE employee_id=? AND date BETWEEN ? AND ? "
                "ORDER BY date",
                (emp_id, from_date, to_date)
            )

            total_hours = 0
            for row in self.c.fetchall():
                self.leave_report_tree.insert(
                    '', 'end',
                    values=(self.to_jalali(row[0]), row[1], row[2])
                )
                total_hours += row[2] if row[2] else 0

            self.leave_summary.config(text=f"{total_hours} ساعت")
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در تولید گزارش مرخصی: {str(e)}")


# ---------- Run ----------
if __name__ == "__main__":
    root = ThemedTk(theme="sun-valley")  # تم زیبا و مدرن
    app = AttendanceSystem(root)
    root.mainloop()




