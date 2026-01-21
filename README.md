# Student Grade Management System

**Name:** Dejonwo Olorunfayokunmi Fawaz  
**Matric Number:** 24/14458
https://github.com/Fawaz-012/student-grade-management.git
---

## Project Overview

A comprehensive command-line application for managing student records, courses, enrollments, and academic grades with automated GPA calculation and transcript generation.

---

## Complete Software Development Life Cycle (SDLC)

### 1. PLANNING PHASE

**Project Objectives:**
- Manage student enrollment and records
- Track course assignments and grades
- Calculate GPA automatically
- Generate student transcripts and reports

**Stakeholders:**
- Teachers/Instructors: Input and manage grades
- Students: View their academic records
- Administration: Generate reports and analytics

**Scope:**
- Student registration and management
- Course creation and enrollment
- Grade entry and calculation
- GPA computation (4.0 scale)
- Transcript generation
- SQLite database for data persistence

**Timeline:**
- Planning: 1 day
- Analysis: 1 day
- Design: 2 days
- Implementation: 4 days
- Testing: 2 days
- Deployment: 1 day

---

### 2. REQUIREMENTS ANALYSIS PHASE

**Functional Requirements:**

1. **Student Management**
   - Register students with student_id, name, email, program
   - Update student information
   - Delete student records
   - Search students by ID or name
   - View all students

2. **Course Management**
   - Add courses with course_code, course_name, credits
   - Update course details
   - Delete courses
   - View all courses

3. **Enrollment Management**
   - Enroll students in courses
   - Drop courses
   - View student enrollments
   - View course roster

4. **Grade Management**
   - Enter grades (A, A-, B+, B, B-, C+, C, D, F)
   - Update grades
   - Calculate GPA based on grade points and credits
   - Grade point mapping: A=4.0, A-=3.7, B+=3.3, B=3.0, B-=2.7, C+=2.3, C=2.0, D=1.0, F=0.0

5. **Reporting**
   - Generate student transcript with semester-wise and cumulative GPA
   - View course roster with grade distribution
   - Calculate semester and cumulative GPA

**Non-Functional Requirements:**
- **Performance:** Database queries < 500ms
- **Data Integrity:** ACID compliance for transactions
- **Usability:** Clear menu-driven interface
- **Portability:** Cross-platform (Windows, Linux, macOS)

**System Requirements:**
- Python 3.8 or higher
- SQLite3 (built-in with Python)
- No external dependencies required

---

### 3. DESIGN PHASE

**System Architecture:**
- **Pattern:** Layered Architecture
  - Presentation Layer: CLI interface (MenuSystem class)
  - Business Logic Layer: Operations and calculations (Student, Course, Enrollment classes)
  - Data Access Layer: Database operations (DatabaseManager class)
  - Database Layer: SQLite storage

**Database Design:**

```sql
-- Students Table
CREATE TABLE students (
    student_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    program TEXT NOT NULL,
    enrollment_date TEXT NOT NULL
);

-- Courses Table
CREATE TABLE courses (
    course_code TEXT PRIMARY KEY,
    course_name TEXT NOT NULL,
    credits INTEGER NOT NULL
);

-- Enrollments Table
CREATE TABLE enrollments (
    enrollment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT NOT NULL,
    course_code TEXT NOT NULL,
    grade TEXT,
    semester TEXT NOT NULL,
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (course_code) REFERENCES courses(course_code) ON DELETE CASCADE,
    UNIQUE(student_id, course_code, semester)
);
```

**Class Design:**

1. **DatabaseManager:** Handles database initialization and connections
2. **Student:** Student entity with CRUD operations
3. **Course:** Course entity with CRUD operations
4. **Enrollment:** Manages enrollments and grade assignments
5. **GradeCalculator:** Utility class for GPA calculations
6. **ReportGenerator:** Generates transcripts and reports
7. **MenuSystem:** CLI interface handler

**Grade Point Scale:**
```
A  = 4.0    A- = 3.7
B+ = 3.3    B  = 3.0    B- = 2.7
C+ = 2.3    C  = 2.0    
D  = 1.0
F  = 0.0
```

---

### 4. IMPLEMENTATION PHASE

**Technology Stack:**
- **Language:** Python 3.8+
- **Database:** SQLite3
- **Architecture:** Object-Oriented Programming (OOP)

**Key Classes Implemented:**

1. **DatabaseManager**
   - `get_connection()`: Creates database connection
   - `initialize_database()`: Creates tables if not exist

2. **Student**
   - `add_student()`: Register new student
   - `update_student()`: Update student information
   - `delete_student()`: Remove student record
   - `get_student()`: Retrieve student by ID
   - `get_all_students()`: List all students
   - `search_students()`: Search by name or ID

3. **Course**
   - `add_course()`: Create new course
   - `update_course()`: Modify course details
   - `delete_course()`: Remove course
   - `get_course()`: Retrieve course by code
   - `get_all_courses()`: List all courses

4. **Enrollment**
   - `enroll_student()`: Enroll student in course
   - `drop_enrollment()`: Drop course enrollment
   - `assign_grade()`: Assign grade to enrollment
   - `get_student_enrollments()`: Get all student courses
   - `get_course_roster()`: Get all students in course

5. **GradeCalculator**
   - `calculate_gpa()`: Calculate GPA from grades and credits
   - `is_valid_grade()`: Validate grade input

6. **ReportGenerator**
   - `generate_transcript()`: Create student transcript
   - `generate_course_report()`: Create course roster report

7. **MenuSystem**
   - Main menu and submenus for all operations
   - User input handling and validation
   - Error message display

**File Structure:**
```
student-grade-management/
│
├── student_grade_system.py   # Main application
├── requirements.txt           # Dependencies (none required)
├── README.md                 # This file
└── student_grades.db         # SQLite database (auto-generated)
```

---

### 5. TESTING PHASE

**Test Cases:**

| Test ID | Test Case | Expected Result | Status |
|---------|-----------|----------------|--------|
| TC001 | Add student with valid data | Student added successfully | ✓ Pass |
| TC002 | Add student with duplicate ID | Error: ID already exists | ✓ Pass |
| TC003 | Add student with duplicate email | Error: Email already exists | ✓ Pass |
| TC004 | Update student information | Student updated successfully | ✓ Pass |
| TC005 | Delete existing student | Student deleted, enrollments cascade | ✓ Pass |
| TC006 | Search student by partial name | Returns matching students | ✓ Pass |
| TC007 | Add course with valid data | Course added successfully | ✓ Pass |
| TC008 | Add course with duplicate code | Error: Course code exists | ✓ Pass |
| TC009 | Enroll student in course | Enrollment created | ✓ Pass |
| TC010 | Enroll student in same course twice | Error: Already enrolled | ✓ Pass |
| TC011 | Assign valid grade | Grade assigned successfully | ✓ Pass |
| TC012 | Assign invalid grade | Error: Invalid grade | ✓ Pass |
| TC013 | Calculate GPA with multiple courses | Correct GPA calculated | ✓ Pass |
| TC014 | Generate transcript | Complete transcript displayed | ✓ Pass |
| TC015 | Generate course report | Roster with grade distribution | ✓ Pass |

**Testing Methods:**
- **Unit Testing:** Individual method testing
- **Integration Testing:** Class interaction testing
- **System Testing:** End-to-end workflow testing
- **User Acceptance Testing:** Manual testing of all features

---

### 6. DEPLOYMENT PHASE

**Deployment Steps:**

1. **Prerequisites:**
   ```bash
   # Ensure Python 3.8+ is installed
   python --version
   ```

2. **Installation:**
   ```bash
   # Clone repository
   git clone <repository-url>
   cd student-grade-management
   ```

3. **Run Application:**
   ```bash
   python student_grade_system.py
   ```

**Deployment Environment:**
- Local machine (developer workstation)
- No server deployment required
- Database file created automatically on first run

---

### 7. MAINTENANCE PHASE

**Planned Enhancements:**
- Export transcripts to PDF
- Email notification system
- Web-based interface
- Attendance tracking
- Multi-semester GPA trends

**Bug Fixes:**
- Monitor and fix reported issues
- Regular security updates
- Database optimization

---

## Installation & Usage

### Installation

1. **Clone the repository:**
   ```bash
   git clone <your-repository-url>
   cd student-grade-management
   ```

2. **Ensure Python 3.8+ is installed:**
   ```bash
   python --version
   ```

3. **No additional dependencies needed** - uses Python built-in libraries only

### Usage

**Run the application:**
```bash
python student_grade_system.py
```

**Main Menu Options:**
1. Student Management
2. Course Management
3. Enrollment Management
4. Grade Management
5. Reports
6. Exit

### Example Workflow

**1. Add a Student:**
```
Student Management → Add Student
Student ID: S001
Name: John Doe
Email: john@example.com
Program: Computer Science
```

**2. Add a Course:**
```
Course Management → Add Course
Course Code: CS101
Course Name: Introduction to Programming
Credits: 3
```

**3. Enroll Student:**
```
Enrollment Management → Enroll Student in Course
Student ID: S001
Course Code: CS101
Semester: Fall2024
```

**4. Assign Grade:**
```
Grade Management → Assign Grade
Student ID: S001
Course Code: CS101
Semester: Fall2024
Grade: A
```

**5. Generate Transcript:**
```
Reports → Student Transcript
Student ID: S001
```

---

## Features

### Core Features
✓ Complete student lifecycle management  
✓ Course catalog management  
✓ Enrollment tracking  
✓ Automated GPA calculation  
✓ Transcript generation  
✓ Grade distribution reports  
✓ Data persistence with SQLite  
✓ Input validation  
✓ Error handling  

### Technical Features
✓ Object-oriented design  
✓ Layered architecture  
✓ Database transactions  
✓ Foreign key constraints  
✓ Cascade deletion  
✓ Type hints for code clarity  

---

## Database Schema

### Entity Relationship

```
students (1) ──────< (M) enrollments (M) >────── (1) courses
```

### Tables

**students:**
- student_id (PK)
- name
- email (UNIQUE)
- program
- enrollment_date

**courses:**
- course_code (PK)
- course_name
- credits

**enrollments:**
- enrollment_id (PK, AUTO)
- student_id (FK)
- course_code (FK)
- grade
- semester
- UNIQUE(student_id, course_code, semester)

---

## Grade Scale

| Letter Grade | Grade Points |
|--------------|--------------|
| A            | 4.0          |
| A-           | 3.7          |
| B+           | 3.3          |
| B            | 3.0          |
| B-           | 2.7          |
| C+           | 2.3          |
| C            | 2.0          |
| D            | 1.0          |
| F            | 0.0          |

**GPA Calculation:**
```
GPA = Σ(Grade Points × Credits) / Σ(Credits)
```

---

## Sample Reports

### Student Transcript Example
```
======================================================================
                          STUDENT TRANSCRIPT
======================================================================

Student ID: S001
Name: John Doe
Program: Computer Science
Email: john@example.com
Enrollment Date: 2024-01-15

Fall2024
----------------------------------------------------------------------
Course Code    Course Name                        Credits   Grade     
----------------------------------------------------------------------
CS101          Introduction to Programming        3         A         
MATH201        Calculus I                         4         B+        

Semester GPA: 3.59

======================================================================
CUMULATIVE GPA: 3.59
======================================================================
```

### Course Report Example
```
======================================================================
                            COURSE ROSTER
======================================================================

Course: CS101 - Introduction to Programming
Credits: 3
Semester: Fall2024

Student ID     Name                     Email                    Grade     
----------------------------------------------------------------------
S001           John Doe                 john@example.com         A         
S002           Jane Smith               jane@example.com         A-        

======================================================================
Total Enrolled: 2

Grade Distribution:
  A: 1
  A-: 1
```

---

## Error Handling

The system handles various error scenarios:
- Duplicate student IDs or emails
- Duplicate course codes
- Invalid grade entries
- Non-existent student/course references
- Database connection failures
- Invalid enrollment attempts

---

## Project Structure

```
student-grade-management/
│
├── student_grade_system.py   # Main application with all classes
│   ├── DatabaseManager        # Database operations
│   ├── GradeCalculator        # GPA calculations
│   ├── Student                # Student CRUD operations
│   ├── Course                 # Course CRUD operations
│   ├── Enrollment             # Enrollment & grade management
│   ├── ReportGenerator        # Transcript & reports
│   ├── MenuSystem             # CLI interface
│   └── main()                 # Entry point
│
├── requirements.txt           # Project dependencies
├── README.md                  # This documentation
└── student_grades.db          # SQLite database (auto-created)
```

---

## Nomenclature Consistency

All names used in design documentation match implementation exactly:

**Classes:** DatabaseManager, Student, Course, Enrollment, GradeCalculator, ReportGenerator, MenuSystem

**Database Tables:** students, courses, enrollments

**Table Columns:** student_id, name, email, program, enrollment_date, course_code, course_name, credits, enrollment_id, grade, semester

**Methods:** add_student, update_student, delete_student, get_student, get_all_students, search_students, add_course, update_course, delete_course, get_course, get_all_courses, enroll_student, drop_enrollment, assign_grade, get_student_enrollments, get_course_roster, calculate_gpa, is_valid_grade, generate_transcript, generate_course_report

---

## Future Enhancements

- **PDF Export:** Generate PDF transcripts
- **Web Interface:** Django/Flask web application
- **Email Notifications:** Grade updates and reports
- **Attendance Module:** Track class attendance
- **Analytics Dashboard:** Visual grade trends
- **Multi-user Support:** Role-based access control
- **Backup System:** Automated database backups
- **Import/Export:** CSV data import/export

---

## Contributing

To contribute to this project:
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

---

## License

This project is created for educational purposes.

---

## Contact

**Developer:** Dejonwo Olorunfayokunnmi Fawaz  
**Email:** dejonwoolorunfayokunmi@gmail.com  
**Matric Number:** 24/14458

---

## Acknowledgments

- Python Software Foundation for Python
- SQLite for the embedded database
- Software Engineering best practices and SDLC methodology

---

**Last Updated:** January 2026
