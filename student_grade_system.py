"""
Student Grade Management System
Complete implementation with database operations, grade calculations, and reporting
"""

import sqlite3
from datetime import datetime
from typing import List, Dict, Optional, Tuple


class DatabaseManager:
    """Handles database initialization and connection management"""
    
    def __init__(self, db_name: str = "student_grades.db"):
        self.db_name = db_name
        self.initialize_database()
    
    def get_connection(self) -> sqlite3.Connection:
        """Create and return database connection"""
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row
        return conn
    
    def initialize_database(self):
        """Create database tables if they don't exist"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Create students table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                student_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                program TEXT NOT NULL,
                enrollment_date TEXT NOT NULL
            )
        ''')
        
        # Create courses table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS courses (
                course_code TEXT PRIMARY KEY,
                course_name TEXT NOT NULL,
                credits INTEGER NOT NULL
            )
        ''')
        
        # Create enrollments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS enrollments (
                enrollment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                course_code TEXT NOT NULL,
                grade TEXT,
                semester TEXT NOT NULL,
                FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
                FOREIGN KEY (course_code) REFERENCES courses(course_code) ON DELETE CASCADE,
                UNIQUE(student_id, course_code, semester)
            )
        ''')
        
        conn.commit()
        conn.close()


class GradeCalculator:
    """Utility class for grade calculations"""
    
    GRADE_POINTS = {
        'A': 4.0, 'A-': 3.7,
        'B+': 3.3, 'B': 3.0, 'B-': 2.7,
        'C+': 2.3, 'C': 2.0,
        'D': 1.0,
        'F': 0.0
    }
    
    @staticmethod
    def calculate_gpa(grades_and_credits: List[Tuple[str, int]]) -> float:
        """
        Calculate GPA from list of (grade, credits) tuples
        Returns GPA rounded to 2 decimal places
        """
        if not grades_and_credits:
            return 0.0
        
        total_points = 0.0
        total_credits = 0
        
        for grade, credits in grades_and_credits:
            if grade and grade in GradeCalculator.GRADE_POINTS:
                total_points += GradeCalculator.GRADE_POINTS[grade] * credits
                total_credits += credits
        
        return round(total_points / total_credits, 2) if total_credits > 0 else 0.0
    
    @staticmethod
    def is_valid_grade(grade: str) -> bool:
        """Check if grade is valid"""
        return grade in GradeCalculator.GRADE_POINTS


class Student:
    """Student entity and operations"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def add_student(self, student_id: str, name: str, email: str, program: str) -> bool:
        """Add new student to database"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            enrollment_date = datetime.now().strftime('%Y-%m-%d')
            
            cursor.execute('''
                INSERT INTO students (student_id, name, email, program, enrollment_date)
                VALUES (?, ?, ?, ?, ?)
            ''', (student_id, name, email, program, enrollment_date))
            
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def update_student(self, student_id: str, name: str = None, 
                      email: str = None, program: str = None) -> bool:
        """Update student information"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        updates = []
        params = []
        
        if name:
            updates.append("name = ?")
            params.append(name)
        if email:
            updates.append("email = ?")
            params.append(email)
        if program:
            updates.append("program = ?")
            params.append(program)
        
        if not updates:
            return False
        
        params.append(student_id)
        query = f"UPDATE students SET {', '.join(updates)} WHERE student_id = ?"
        
        cursor.execute(query, params)
        affected = cursor.rowcount
        conn.commit()
        conn.close()
        
        return affected > 0
    
    def delete_student(self, student_id: str) -> bool:
        """Delete student from database"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM students WHERE student_id = ?", (student_id,))
        affected = cursor.rowcount
        
        conn.commit()
        conn.close()
        
        return affected > 0
    
    def get_student(self, student_id: str) -> Optional[Dict]:
        """Retrieve student by ID"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM students WHERE student_id = ?", (student_id,))
        row = cursor.fetchone()
        
        conn.close()
        
        return dict(row) if row else None
    
    def get_all_students(self) -> List[Dict]:
        """Retrieve all students"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM students ORDER BY name")
        rows = cursor.fetchall()
        
        conn.close()
        
        return [dict(row) for row in rows]
    
    def search_students(self, search_term: str) -> List[Dict]:
        """Search students by name or ID"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM students 
            WHERE student_id LIKE ? OR name LIKE ?
            ORDER BY name
        ''', (f'%{search_term}%', f'%{search_term}%'))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]


class Course:
    """Course entity and operations"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def add_course(self, course_code: str, course_name: str, credits: int) -> bool:
        """Add new course"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO courses (course_code, course_name, credits)
                VALUES (?, ?, ?)
            ''', (course_code, course_name, credits))
            
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def update_course(self, course_code: str, course_name: str = None, 
                     credits: int = None) -> bool:
        """Update course information"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        updates = []
        params = []
        
        if course_name:
            updates.append("course_name = ?")
            params.append(course_name)
        if credits is not None:
            updates.append("credits = ?")
            params.append(credits)
        
        if not updates:
            return False
        
        params.append(course_code)
        query = f"UPDATE courses SET {', '.join(updates)} WHERE course_code = ?"
        
        cursor.execute(query, params)
        affected = cursor.rowcount
        conn.commit()
        conn.close()
        
        return affected > 0
    
    def delete_course(self, course_code: str) -> bool:
        """Delete course"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM courses WHERE course_code = ?", (course_code,))
        affected = cursor.rowcount
        
        conn.commit()
        conn.close()
        
        return affected > 0
    
    def get_course(self, course_code: str) -> Optional[Dict]:
        """Retrieve course by code"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM courses WHERE course_code = ?", (course_code,))
        row = cursor.fetchone()
        
        conn.close()
        
        return dict(row) if row else None
    
    def get_all_courses(self) -> List[Dict]:
        """Retrieve all courses"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM courses ORDER BY course_code")
        rows = cursor.fetchall()
        
        conn.close()
        
        return [dict(row) for row in rows]


class Enrollment:
    """Enrollment and grade management"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def enroll_student(self, student_id: str, course_code: str, semester: str) -> bool:
        """Enroll student in course"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO enrollments (student_id, course_code, semester)
                VALUES (?, ?, ?)
            ''', (student_id, course_code, semester))
            
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def drop_enrollment(self, student_id: str, course_code: str, semester: str) -> bool:
        """Drop student from course"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            DELETE FROM enrollments 
            WHERE student_id = ? AND course_code = ? AND semester = ?
        ''', (student_id, course_code, semester))
        
        affected = cursor.rowcount
        conn.commit()
        conn.close()
        
        return affected > 0
    
    def assign_grade(self, student_id: str, course_code: str, 
                    semester: str, grade: str) -> bool:
        """Assign grade to student enrollment"""
        if not GradeCalculator.is_valid_grade(grade):
            return False
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE enrollments 
            SET grade = ?
            WHERE student_id = ? AND course_code = ? AND semester = ?
        ''', (grade, student_id, course_code, semester))
        
        affected = cursor.rowcount
        conn.commit()
        conn.close()
        
        return affected > 0
    
    def get_student_enrollments(self, student_id: str) -> List[Dict]:
        """Get all enrollments for a student"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT e.*, c.course_name, c.credits
            FROM enrollments e
            JOIN courses c ON e.course_code = c.course_code
            WHERE e.student_id = ?
            ORDER BY e.semester, e.course_code
        ''', (student_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_course_roster(self, course_code: str, semester: str) -> List[Dict]:
        """Get all students enrolled in a course for a semester"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT e.*, s.name, s.email
            FROM enrollments e
            JOIN students s ON e.student_id = s.student_id
            WHERE e.course_code = ? AND e.semester = ?
            ORDER BY s.name
        ''', (course_code, semester))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]


class ReportGenerator:
    """Generate reports and transcripts"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
        self.enrollment = Enrollment(db_manager)
    
    def generate_transcript(self, student_id: str) -> str:
        """Generate student transcript"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Get student info
        cursor.execute("SELECT * FROM students WHERE student_id = ?", (student_id,))
        student = cursor.fetchone()
        
        if not student:
            return "Student not found"
        
        # Get enrollments
        enrollments = self.enrollment.get_student_enrollments(student_id)
        
        conn.close()
        
        # Build transcript
        transcript = "\n" + "="*70 + "\n"
        transcript += "STUDENT TRANSCRIPT".center(70) + "\n"
        transcript += "="*70 + "\n\n"
        
        transcript += f"Student ID: {student['student_id']}\n"
        transcript += f"Name: {student['name']}\n"
        transcript += f"Program: {student['program']}\n"
        transcript += f"Email: {student['email']}\n"
        transcript += f"Enrollment Date: {student['enrollment_date']}\n\n"
        
        if not enrollments:
            transcript += "No courses enrolled.\n"
            return transcript
        
        # Group by semester
        semesters = {}
        for enrollment in enrollments:
            sem = enrollment['semester']
            if sem not in semesters:
                semesters[sem] = []
            semesters[sem].append(enrollment)
        
        # Calculate overall GPA
        all_grades = [(e['grade'], e['credits']) for e in enrollments if e['grade']]
        overall_gpa = GradeCalculator.calculate_gpa(all_grades)
        
        # Print semester-wise
        for semester in sorted(semesters.keys()):
            transcript += f"\n{semester}\n"
            transcript += "-"*70 + "\n"
            transcript += f"{'Course Code':<15}{'Course Name':<30}{'Credits':<10}{'Grade':<10}\n"
            transcript += "-"*70 + "\n"
            
            sem_grades = []
            for e in semesters[semester]:
                transcript += f"{e['course_code']:<15}{e['course_name']:<30}"
                transcript += f"{e['credits']:<10}{e['grade'] or 'N/A':<10}\n"
                if e['grade']:
                    sem_grades.append((e['grade'], e['credits']))
            
            if sem_grades:
                sem_gpa = GradeCalculator.calculate_gpa(sem_grades)
                transcript += f"\nSemester GPA: {sem_gpa}\n"
        
        transcript += "\n" + "="*70 + "\n"
        transcript += f"CUMULATIVE GPA: {overall_gpa}\n"
        transcript += "="*70 + "\n"
        
        return transcript
    
    def generate_course_report(self, course_code: str, semester: str) -> str:
        """Generate course roster with grades"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM courses WHERE course_code = ?", (course_code,))
        course = cursor.fetchone()
        
        if not course:
            return "Course not found"
        
        roster = self.enrollment.get_course_roster(course_code, semester)
        conn.close()
        
        report = "\n" + "="*70 + "\n"
        report += "COURSE ROSTER".center(70) + "\n"
        report += "="*70 + "\n\n"
        
        report += f"Course: {course['course_code']} - {course['course_name']}\n"
        report += f"Credits: {course['credits']}\n"
        report += f"Semester: {semester}\n\n"
        
        if not roster:
            report += "No students enrolled.\n"
            return report
        
        report += f"{'Student ID':<15}{'Name':<25}{'Email':<25}{'Grade':<10}\n"
        report += "-"*70 + "\n"
        
        grade_dist = {}
        for student in roster:
            report += f"{student['student_id']:<15}{student['name']:<25}"
            report += f"{student['email']:<25}{student['grade'] or 'N/A':<10}\n"
            
            if student['grade']:
                grade_dist[student['grade']] = grade_dist.get(student['grade'], 0) + 1
        
        report += "\n" + "="*70 + "\n"
        report += f"Total Enrolled: {len(roster)}\n"
        
        if grade_dist:
            report += "\nGrade Distribution:\n"
            for grade in sorted(grade_dist.keys(), 
                              key=lambda x: GradeCalculator.GRADE_POINTS.get(x, 0), 
                              reverse=True):
                report += f"  {grade}: {grade_dist[grade]}\n"
        
        return report


class MenuSystem:
    """CLI Menu Interface"""
    
    def __init__(self):
        self.db_manager = DatabaseManager()
        self.student = Student(self.db_manager)
        self.course = Course(self.db_manager)
        self.enrollment = Enrollment(self.db_manager)
        self.report = ReportGenerator(self.db_manager)
    
    def display_main_menu(self):
        """Display main menu"""
        print("\n" + "="*50)
        print("STUDENT GRADE MANAGEMENT SYSTEM".center(50))
        print("="*50)
        print("1. Student Management")
        print("2. Course Management")
        print("3. Enrollment Management")
        print("4. Grade Management")
        print("5. Reports")
        print("6. Exit")
        print("="*50)
    
    def student_menu(self):
        """Student management submenu"""
        while True:
            print("\n--- STUDENT MANAGEMENT ---")
            print("1. Add Student")
            print("2. Update Student")
            print("3. Delete Student")
            print("4. View Student")
            print("5. View All Students")
            print("6. Search Students")
            print("7. Back to Main Menu")
            
            choice = input("\nEnter choice: ").strip()
            
            if choice == '1':
                self.add_student()
            elif choice == '2':
                self.update_student()
            elif choice == '3':
                self.delete_student()
            elif choice == '4':
                self.view_student()
            elif choice == '5':
                self.view_all_students()
            elif choice == '6':
                self.search_students()
            elif choice == '7':
                break
    
    def add_student(self):
        """Add new student"""
        print("\n--- ADD NEW STUDENT ---")
        student_id = input("Student ID: ").strip()
        name = input("Name: ").strip()
        email = input("Email: ").strip()
        program = input("Program: ").strip()
        
        if self.student.add_student(student_id, name, email, program):
            print(f"✓ Student {student_id} added successfully!")
        else:
            print("✗ Error: Student ID or Email already exists!")
    
    def update_student(self):
        """Update student information"""
        print("\n--- UPDATE STUDENT ---")
        student_id = input("Student ID: ").strip()
        
        student_data = self.student.get_student(student_id)
        if not student_data:
            print("✗ Student not found!")
            return
        
        print(f"\nCurrent: {student_data['name']} | {student_data['email']} | {student_data['program']}")
        print("(Press Enter to keep current value)")
        
        name = input("New Name: ").strip() or None
        email = input("New Email: ").strip() or None
        program = input("New Program: ").strip() or None
        
        if self.student.update_student(student_id, name, email, program):
            print("✓ Student updated successfully!")
        else:
            print("✗ Update failed!")
    
    def delete_student(self):
        """Delete student"""
        print("\n--- DELETE STUDENT ---")
        student_id = input("Student ID: ").strip()
        
        confirm = input(f"Delete student {student_id}? (yes/no): ").strip().lower()
        if confirm == 'yes':
            if self.student.delete_student(student_id):
                print("✓ Student deleted!")
            else:
                print("✗ Student not found!")
    
    def view_student(self):
        """View single student"""
        print("\n--- VIEW STUDENT ---")
        student_id = input("Student ID: ").strip()
        
        student_data = self.student.get_student(student_id)
        if student_data:
            print(f"\nID: {student_data['student_id']}")
            print(f"Name: {student_data['name']}")
            print(f"Email: {student_data['email']}")
            print(f"Program: {student_data['program']}")
            print(f"Enrolled: {student_data['enrollment_date']}")
        else:
            print("✗ Student not found!")
    
    def view_all_students(self):
        """View all students"""
        students = self.student.get_all_students()
        
        if not students:
            print("\nNo students found.")
            return
        
        print(f"\n{'ID':<15}{'Name':<25}{'Program':<20}{'Email':<30}")
        print("-"*90)
        for s in students:
            print(f"{s['student_id']:<15}{s['name']:<25}{s['program']:<20}{s['email']:<30}")
    
    def search_students(self):
        """Search students"""
        print("\n--- SEARCH STUDENTS ---")
        search_term = input("Search (ID or Name): ").strip()
        
        results = self.student.search_students(search_term)
        
        if not results:
            print("\nNo students found.")
            return
        
        print(f"\n{'ID':<15}{'Name':<25}{'Program':<20}{'Email':<30}")
        print("-"*90)
        for s in results:
            print(f"{s['student_id']:<15}{s['name']:<25}{s['program']:<20}{s['email']:<30}")
    
    def course_menu(self):
        """Course management submenu"""
        while True:
            print("\n--- COURSE MANAGEMENT ---")
            print("1. Add Course")
            print("2. Update Course")
            print("3. Delete Course")
            print("4. View Course")
            print("5. View All Courses")
            print("6. Back to Main Menu")
            
            choice = input("\nEnter choice: ").strip()
            
            if choice == '1':
                self.add_course()
            elif choice == '2':
                self.update_course()
            elif choice == '3':
                self.delete_course()
            elif choice == '4':
                self.view_course()
            elif choice == '5':
                self.view_all_courses()
            elif choice == '6':
                break
    
    def add_course(self):
        """Add new course"""
        print("\n--- ADD NEW COURSE ---")
        course_code = input("Course Code: ").strip().upper()
        course_name = input("Course Name: ").strip()
        credits = input("Credits: ").strip()
        
        try:
            credits = int(credits)
            if self.course.add_course(course_code, course_name, credits):
                print(f"✓ Course {course_code} added successfully!")
            else:
                print("✗ Error: Course code already exists!")
        except ValueError:
            print("✗ Invalid credits value!")
    
    def update_course(self):
        """Update course"""
        print("\n--- UPDATE COURSE ---")
        course_code = input("Course Code: ").strip().upper()
        
        course_data = self.course.get_course(course_code)
        if not course_data:
            print("✗ Course not found!")
            return
        
        print(f"\nCurrent: {course_data['course_name']} | {course_data['credits']} credits")
        print("(Press Enter to keep current value)")
        
        course_name = input("New Course Name: ").strip() or None
        credits_input = input("New Credits: ").strip()
        credits = int(credits_input) if credits_input else None
        
        if self.course.update_course(course_code, course_name, credits):
            print("✓ Course updated successfully!")
        else:
            print("✗ Update failed!")
    
    def delete_course(self):
        """Delete course"""
        print("\n--- DELETE COURSE ---")
        course_code = input("Course Code: ").strip().upper()
        
        confirm = input(f"Delete course {course_code}? (yes/no): ").strip().lower()
        if confirm == 'yes':
            if self.course.delete_course(course_code):
                print("✓ Course deleted!")
            else:
                print("✗ Course not found!")
    
    def view_course(self):
        """View single course"""
        print("\n--- VIEW COURSE ---")
        course_code = input("Course Code: ").strip().upper()
        
        course_data = self.course.get_course(course_code)
        if course_data:
            print(f"\nCode: {course_data['course_code']}")
            print(f"Name: {course_data['course_name']}")
            print(f"Credits: {course_data['credits']}")
        else:
            print("✗ Course not found!")
    
    def view_all_courses(self):
        """View all courses"""
        courses = self.course.get_all_courses()
        
        if not courses:
            print("\nNo courses found.")
            return
        
        print(f"\n{'Code':<15}{'Course Name':<40}{'Credits':<10}")
        print("-"*65)
        for c in courses:
            print(f"{c['course_code']:<15}{c['course_name']:<40}{c['credits']:<10}")
    
    def enrollment_menu(self):
        """Enrollment management submenu"""
        while True:
            print("\n--- ENROLLMENT MANAGEMENT ---")
            print("1. Enroll Student in Course")
            print("2. Drop Student from Course")
            print("3. View Student Enrollments")
            print("4. View Course Roster")
            print("5. Back to Main Menu")
            
            choice = input("\nEnter choice: ").strip()
            
            if choice == '1':
                self.enroll_student()
            elif choice == '2':
                self.drop_enrollment()
            elif choice == '3':
                self.view_student_enrollments()
            elif choice == '4':
                self.view_course_roster()
            elif choice == '5':
                break
    
    def enroll_student(self):
        """Enroll student in course"""
        print("\n--- ENROLL STUDENT ---")
        student_id = input("Student ID: ").strip()
        course_code = input("Course Code: ").strip().upper()
        semester = input("Semester (e.g., Fall2024): ").strip()
        
        if self.enrollment.enroll_student(student_id, course_code, semester):
            print(f"✓ Student {student_id} enrolled in {course_code}!")
        else:
            print("✗ Enrollment failed! Check if student/course exists or already enrolled.")
    
    def drop_enrollment(self):
        """Drop enrollment"""
        print("\n--- DROP ENROLLMENT ---")
        student_id = input("Student ID: ").strip()
        course_code = input("Course Code: ").strip().upper()
        semester = input("Semester: ").strip()
        
        if self.enrollment.drop_enrollment(student_id, course_code, semester):
            print("✓ Enrollment dropped!")
        else:
            print("✗ Enrollment not found!")
    
    def view_student_enrollments(self):
        """View student enrollments"""
        print("\n--- STUDENT ENROLLMENTS ---")
        student_id = input("Student ID: ").strip()
        
        enrollments = self.enrollment.get_student_enrollments(student_id)
        
        if not enrollments:
            print("\nNo enrollments found.")
            return
        
        print(f"\n{'Semester':<15}{'Course':<15}{'Course Name':<30}{'Credits':<10}{'Grade':<10}")
        print("-"*80)
        for e in enrollments:
            print(f"{e['semester']:<15}{e['course_code']:<15}{e['course_name']:<30}"
                  f"{e['credits']:<10}{e['grade'] or 'N/A':<10}")
    
    def view_course_roster(self):
        """View course roster"""
        print("\n--- COURSE ROSTER ---")
        course_code = input("Course Code: ").strip().upper()
        semester = input("Semester: ").strip()
        
        roster = self.enrollment.get_course_roster(course_code, semester)
        
        if not roster:
            print("\nNo students enrolled.")
            return
        
        print(f"\n{'Student ID':<15}{'Name':<25}{'Grade':<10}")
        print("-"*50)
        for s in roster:
            print(f"{s['student_id']:<15}{s['name']:<25}{s['grade'] or 'N/A':<10}")
    
    def grade_menu(self):
        """Grade management submenu"""
        while True:
            print("\n--- GRADE MANAGEMENT ---")
            print("1. Assign Grade")
            print("2. View Student Grades")
            print("3. Calculate Student GPA")
            print("4. Back to Main Menu")
            
            choice = input("\nEnter choice: ").strip()
            
            if choice == '1':
                self.assign_grade()
            elif choice == '2':
                self.view_student_enrollments()
            elif choice == '3':
                self.calculate_gpa()
            elif choice == '4':
                break
    
    def assign_grade(self):
        """Assign grade to student"""
        print("\n--- ASSIGN GRADE ---")
        print("Valid grades: A, A-, B+, B, B-, C+, C, D, F")
        
        student_id = input("Student ID: ").strip()
        course_code = input("Course Code: ").strip().upper()
        semester = input("Semester: ").strip()
        grade = input("Grade: ").strip().upper()
        
        if self.enrollment.assign_grade(student_id, course_code, semester, grade):
            print(f"✓ Grade {grade} assigned successfully!")
        else:
            print("✗ Failed! Check enrollment exists and grade is valid.")
    
    def calculate_gpa(self):
        """Calculate and display student GPA"""
        print("\n--- CALCULATE GPA ---")
        student_id = input("Student ID: ").strip()
        
        enrollments = self.enrollment.get_student_enrollments(student_id)
        
        if not enrollments:
            print("\nNo enrollments found.")
            return
        
        grades_credits = [(e['grade'], e['credits']) for e in enrollments if e['grade']]
        
        if not grades_credits:
            print("\nNo grades assigned yet.")
            return
        
        gpa = GradeCalculator.calculate_gpa(grades_credits)
        
        print(f"\n{'Course':<15}{'Credits':<10}{'Grade':<10}{'Points':<10}")
        print("-"*45)
        for e in enrollments:
            if e['grade']:
                points = GradeCalculator.GRADE_POINTS.get(e['grade'], 0) * e['credits']
                print(f"{e['course_code']:<15}{e['credits']:<10}{e['grade']:<10}{points:<10.2f}")
        
        print("-"*45)
        print(f"\nCumulative GPA: {gpa}")
    
    def report_menu(self):
        """Reports submenu"""
        while True:
            print("\n--- REPORTS ---")
            print("1. Student Transcript")
            print("2. Course Report")
            print("3. Back to Main Menu")
            
            choice = input("\nEnter choice: ").strip()
            
            if choice == '1':
                self.student_transcript()
            elif choice == '2':
                self.course_report()
            elif choice == '3':
                break
    
    def student_transcript(self):
        """Generate student transcript"""
        print("\n--- STUDENT TRANSCRIPT ---")
        student_id = input("Student ID: ").strip()
        
        transcript = self.report.generate_transcript(student_id)
        print(transcript)
    
    def course_report(self):
        """Generate course report"""
        print("\n--- COURSE REPORT ---")
        course_code = input("Course Code: ").strip().upper()
        semester = input("Semester: ").strip()
        
        report = self.report.generate_course_report(course_code, semester)
        print(report)
    
    def run(self):
        """Main application loop"""
        print("\nWelcome to Student Grade Management System!")
        
        while True:
            self.display_main_menu()
            choice = input("\nEnter choice: ").strip()
            
            if choice == '1':
                self.student_menu()
            elif choice == '2':
                self.course_menu()
            elif choice == '3':
                self.enrollment_menu()
            elif choice == '4':
                self.grade_menu()
            elif choice == '5':
                self.report_menu()
            elif choice == '6':
                print("\nThank you for using Student Grade Management System!")
                print("Goodbye!\n")
                break
            else:
                print("\n✗ Invalid choice! Please try again.")


def main():
    """Application entry point"""
    app = MenuSystem()
    app.run()


if __name__ == "__main__":
    main()