"""
Test Suite for Student Grade Management System
Demonstrates testing phase of SDLC
"""

import os
import sqlite3
from student_grade_system import (
    DatabaseManager, Student, Course, Enrollment, 
    GradeCalculator, ReportGenerator
)


class TestStudentGradeSystem:
    """Test suite for the Student Grade Management System"""
    
    def __init__(self):
        self.test_db = "test_student_grades.db"
        self.setup()
    
    def setup(self):
        """Setup test environment"""
        # Remove existing test database
        if os.path.exists(self.test_db):
            os.remove(self.test_db)
        
        # Initialize test database
        self.db_manager = DatabaseManager(self.test_db)
        self.student = Student(self.db_manager)
        self.course = Course(self.db_manager)
        self.enrollment = Enrollment(self.db_manager)
        self.report = ReportGenerator(self.db_manager)
    
    def teardown(self):
        """Cleanup test environment"""
        if os.path.exists(self.test_db):
            os.remove(self.test_db)
    
    def test_add_student(self):
        """TC001: Test adding a student with valid data"""
        print("\n[TC001] Testing: Add student with valid data")
        result = self.student.add_student(
            "S001", "John Doe", "john@test.com", "Computer Science"
        )
        assert result == True, "Failed to add student"
        
        student = self.student.get_student("S001")
        assert student is not None, "Student not found after adding"
        assert student['name'] == "John Doe", "Student name mismatch"
        print("✓ PASS: Student added successfully")
    
    def test_duplicate_student_id(self):
        """TC002: Test adding student with duplicate ID"""
        print("\n[TC002] Testing: Add student with duplicate ID")
        self.student.add_student("S002", "Jane Doe", "jane@test.com", "Math")
        result = self.student.add_student("S002", "John Smith", "john@test.com", "Physics")
        assert result == False, "Should fail on duplicate ID"
        print("✓ PASS: Duplicate ID rejected")
    
    def test_duplicate_email(self):
        """TC003: Test adding student with duplicate email"""
        print("\n[TC003] Testing: Add student with duplicate email")
        self.student.add_student("S003", "Alice", "alice@test.com", "Biology")
        result = self.student.add_student("S004", "Bob", "alice@test.com", "Chemistry")
        assert result == False, "Should fail on duplicate email"
        print("✓ PASS: Duplicate email rejected")
    
    def test_update_student(self):
        """TC004: Test updating student information"""
        print("\n[TC004] Testing: Update student information")
        self.student.add_student("S005", "Charlie", "charlie@test.com", "English")
        result = self.student.update_student("S005", name="Charles Updated")
        assert result == True, "Failed to update student"
        
        student = self.student.get_student("S005")
        assert student['name'] == "Charles Updated", "Student name not updated"
        print("✓ PASS: Student updated successfully")
    
    def test_delete_student(self):
        """TC005: Test deleting a student"""
        print("\n[TC005] Testing: Delete student")
        self.student.add_student("S006", "David", "david@test.com", "History")
        result = self.student.delete_student("S006")
        assert result == True, "Failed to delete student"
        
        student = self.student.get_student("S006")
        assert student is None, "Student still exists after deletion"
        print("✓ PASS: Student deleted successfully")
    
    def test_search_students(self):
        """TC006: Test searching students"""
        print("\n[TC006] Testing: Search students by name")
        self.student.add_student("S007", "Emily Wilson", "emily@test.com", "Art")
        self.student.add_student("S008", "Emma Watson", "emma@test.com", "Drama")
        
        results = self.student.search_students("Em")
        assert len(results) >= 2, "Search should find multiple students"
        print(f"✓ PASS: Found {len(results)} students matching 'Em'")
    
    def test_add_course(self):
        """TC007: Test adding a course"""
        print("\n[TC007] Testing: Add course with valid data")
        result = self.course.add_course("CS101", "Intro to Programming", 3)
        assert result == True, "Failed to add course"
        
        course = self.course.get_course("CS101")
        assert course is not None, "Course not found"
        assert course['course_name'] == "Intro to Programming", "Course name mismatch"
        print("✓ PASS: Course added successfully")
    
    def test_duplicate_course_code(self):
        """TC008: Test adding course with duplicate code"""
        print("\n[TC008] Testing: Add course with duplicate code")
        self.course.add_course("MATH101", "Calculus", 4)
        result = self.course.add_course("MATH101", "Algebra", 3)
        assert result == False, "Should fail on duplicate course code"
        print("✓ PASS: Duplicate course code rejected")
    
    def test_enroll_student(self):
        """TC009: Test enrolling student in course"""
        print("\n[TC009] Testing: Enroll student in course")
        self.student.add_student("S009", "Frank", "frank@test.com", "CS")
        self.course.add_course("CS102", "Data Structures", 3)
        
        result = self.enrollment.enroll_student("S009", "CS102", "Fall2024")
        assert result == True, "Failed to enroll student"
        
        enrollments = self.enrollment.get_student_enrollments("S009")
        assert len(enrollments) == 1, "Enrollment not found"
        print("✓ PASS: Student enrolled successfully")
    
    def test_duplicate_enrollment(self):
        """TC010: Test enrolling student in same course twice"""
        print("\n[TC010] Testing: Duplicate enrollment")
        self.student.add_student("S010", "Grace", "grace@test.com", "Math")
        self.course.add_course("MATH201", "Linear Algebra", 3)
        
        self.enrollment.enroll_student("S010", "MATH201", "Fall2024")
        result = self.enrollment.enroll_student("S010", "MATH201", "Fall2024")
        assert result == False, "Should fail on duplicate enrollment"
        print("✓ PASS: Duplicate enrollment rejected")
    
    def test_assign_valid_grade(self):
        """TC011: Test assigning valid grade"""
        print("\n[TC011] Testing: Assign valid grade")
        self.student.add_student("S011", "Henry", "henry@test.com", "Physics")
        self.course.add_course("PHY101", "Physics I", 4)
        self.enrollment.enroll_student("S011", "PHY101", "Fall2024")
        
        result = self.enrollment.assign_grade("S011", "PHY101", "Fall2024", "A")
        assert result == True, "Failed to assign grade"
        
        enrollments = self.enrollment.get_student_enrollments("S011")
        assert enrollments[0]['grade'] == "A", "Grade not assigned correctly"
        print("✓ PASS: Valid grade assigned successfully")
    
    def test_assign_invalid_grade(self):
        """TC012: Test assigning invalid grade"""
        print("\n[TC012] Testing: Assign invalid grade")
        self.student.add_student("S012", "Iris", "iris@test.com", "Chem")
        self.course.add_course("CHEM101", "Chemistry I", 4)
        self.enrollment.enroll_student("S012", "CHEM101", "Fall2024")
        
        result = self.enrollment.assign_grade("S012", "CHEM101", "Fall2024", "X")
        assert result == False, "Should fail on invalid grade"
        print("✓ PASS: Invalid grade rejected")
    
    def test_calculate_gpa(self):
        """TC013: Test GPA calculation"""
        print("\n[TC013] Testing: Calculate GPA")
        grades_credits = [
            ("A", 3),   # 4.0 * 3 = 12.0
            ("B+", 4),  # 3.3 * 4 = 13.2
            ("B", 3)    # 3.0 * 3 = 9.0
        ]
        # Total: 34.2 / 10 = 3.42
        
        gpa = GradeCalculator.calculate_gpa(grades_credits)
        expected_gpa = 3.42
        assert gpa == expected_gpa, f"GPA mismatch: expected {expected_gpa}, got {gpa}"
        print(f"✓ PASS: GPA calculated correctly: {gpa}")
    
    def test_generate_transcript(self):
        """TC014: Test transcript generation"""
        print("\n[TC014] Testing: Generate transcript")
        # Setup student with courses and grades
        self.student.add_student("S013", "Jack", "jack@test.com", "Engineering")
        self.course.add_course("ENG101", "Engineering Basics", 3)
        self.course.add_course("ENG102", "Advanced Engineering", 4)
        
        self.enrollment.enroll_student("S013", "ENG101", "Fall2024")
        self.enrollment.enroll_student("S013", "ENG102", "Fall2024")
        self.enrollment.assign_grade("S013", "ENG101", "Fall2024", "A")
        self.enrollment.assign_grade("S013", "ENG102", "Fall2024", "B+")
        
        transcript = self.report.generate_transcript("S013")
        assert "Jack" in transcript, "Student name not in transcript"
        assert "ENG101" in transcript, "Course not in transcript"
        assert "CUMULATIVE GPA" in transcript, "GPA not in transcript"
        print("✓ PASS: Transcript generated successfully")
    
    def test_generate_course_report(self):
        """TC015: Test course report generation"""
        print("\n[TC015] Testing: Generate course report")
        self.student.add_student("S014", "Kelly", "kelly@test.com", "Business")
        self.student.add_student("S015", "Leo", "leo@test.com", "Business")
        self.course.add_course("BUS101", "Business Fundamentals", 3)
        
        self.enrollment.enroll_student("S014", "BUS101", "Fall2024")
        self.enrollment.enroll_student("S015", "BUS101", "Fall2024")
        self.enrollment.assign_grade("S014", "BUS101", "Fall2024", "A")
        self.enrollment.assign_grade("S015", "BUS101", "Fall2024", "A-")
        
        report = self.report.generate_course_report("BUS101", "Fall2024")
        assert "Business Fundamentals" in report, "Course name not in report"
        assert "Kelly" in report, "Student not in report"
        assert "Grade Distribution" in report, "Grade distribution not in report"
        print("✓ PASS: Course report generated successfully")
    
    def run_all_tests(self):
        """Run all test cases"""
        print("\n" + "="*70)
        print("STUDENT GRADE MANAGEMENT SYSTEM - TEST SUITE".center(70))
        print("="*70)
        
        tests = [
            self.test_add_student,
            self.test_duplicate_student_id,
            self.test_duplicate_email,
            self.test_update_student,
            self.test_delete_student,
            self.test_search_students,
            self.test_add_course,
            self.test_duplicate_course_code,
            self.test_enroll_student,
            self.test_duplicate_enrollment,
            self.test_assign_valid_grade,
            self.test_assign_invalid_grade,
            self.test_calculate_gpa,
            self.test_generate_transcript,
            self.test_generate_course_report
        ]
        
        passed = 0
        failed = 0
        
        for test in tests:
            try:
                self.setup()  # Fresh setup for each test
                test()
                passed += 1
            except AssertionError as e:
                failed += 1
                print(f"✗ FAIL: {e}")
            except Exception as e:
                failed += 1
                print(f"✗ ERROR: {e}")
        
        print("\n" + "="*70)
        print(f"TEST RESULTS: {passed} PASSED, {failed} FAILED")
        print("="*70)
        
        self.teardown()
        
        return failed == 0


def main():
    """Run test suite"""
    test_suite = TestStudentGradeSystem()
    success = test_suite.run_all_tests()
    
    if success:
        print("\n✓ ALL TESTS PASSED!")
        return 0
    else:
        print("\n✗ SOME TESTS FAILED!")
        return 1


if __name__ == "__main__":
    exit(main())