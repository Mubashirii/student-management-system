import json
import os
from datetime import datetime
from typing import List, Optional, Dict

class Student:
    """Student class representing individual student records"""
    
    def __init__(self, student_id: str, name: str, grade: str):
        """
        Initialize a Student object
        
        Args:
            student_id: Unique student identifier
            name: Full name of the student
            grade: Current grade/score (e.g., "A", "B", "85%", etc.)
        """
        self.student_id = student_id
        self.name = name
        self.grade = grade
        self.created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.updated_at = self.created_at
    
    def to_dict(self) -> Dict:
        """Convert student object to dictionary for JSON serialization"""
        return {
            "student_id": self.student_id,
            "name": self.name,
            "grade": self.grade,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Student':
        """Create Student object from dictionary"""
        student = cls(data["student_id"], data["name"], data["grade"])
        student.created_at = data.get("created_at", student.created_at)
        student.updated_at = data.get("updated_at", student.updated_at)
        return student
    
    def update(self, name: Optional[str] = None, grade: Optional[str] = None):
        """Update student information"""
        if name:
            self.name = name
        if grade:
            self.grade = grade
        self.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def __str__(self) -> str:
        """String representation of student"""
        return f"ID: {self.student_id} | Name: {self.name} | Grade: {self.grade}"
    
    def __repr__(self) -> str:
        return self.__str__()


class StudentManager:
    """Manager class to handle all student operations"""
    
    def __init__(self, data_file: str = "students.json"):
        """
        Initialize the Student Manager
        
        Args:
            data_file: Path to the JSON file for persistence
        """
        self.data_file = data_file
        self.students: Dict[str, Student] = {}  # student_id -> Student object
        self.load_data()
    
    def load_data(self) -> None:
        """Load student data from JSON file"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as file:
                    data = json.load(file)
                    self.students = {
                        student_id: Student.from_dict(student_data)
                        for student_id, student_data in data.items()
                    }
                print(f"✅ Loaded {len(self.students)} student records.")
            except (json.JSONDecodeError, IOError) as e:
                print(f"⚠️  Error loading data: {e}. Starting with empty database.")
                self.students = {}
        else:
            print("ℹ️  No existing data file found. Starting fresh.")
            self.students = {}
    
    def save_data(self) -> None:
        """Save student data to JSON file"""
        try:
            data = {
                student_id: student.to_dict()
                for student_id, student in self.students.items()
            }
            with open(self.data_file, 'w') as file:
                json.dump(data, file, indent=2)
            print("✅ Data saved successfully.")
        except IOError as e:
            print(f"❌ Error saving data: {e}")
    
    def add_student(self, student_id: str, name: str, grade: str) -> bool:
        """
        Add a new student
        
        Args:
            student_id: Unique student ID
            name: Student name
            grade: Student grade
        
        Returns:
            bool: True if successful, False otherwise
        """
        # Validate unique ID
        if student_id in self.students:
            print(f"❌ Student with ID '{student_id}' already exists!")
            return False
        
        # Validate input
        if not student_id.strip() or not name.strip():
            print("❌ Student ID and Name cannot be empty!")
            return False
        
        # Create and add student
        student = Student(student_id, name.strip(), grade.strip())
        self.students[student_id] = student
        self.save_data()
        print(f"✅ Student '{name}' added successfully!")
        return True
    
    def update_student(self, student_id: str, name: Optional[str] = None, grade: Optional[str] = None) -> bool:
        """
        Update an existing student's information
        
        Args:
            student_id: ID of student to update
            name: New name (optional)
            grade: New grade (optional)
        
        Returns:
            bool: True if successful, False otherwise
        """
        if student_id not in self.students:
            print(f"❌ Student with ID '{student_id}' not found!")
            return False
        
        if not name and not grade:
            print("❌ At least one field (name or grade) must be provided for update!")
            return False
        
        student = self.students[student_id]
        student.update(name, grade)
        self.save_data()
        print(f"✅ Student '{student_id}' updated successfully!")
        return True
    
    def delete_student(self, student_id: str) -> bool:
        """
        Delete a student by ID
        
        Args:
            student_id: ID of student to delete
        
        Returns:
            bool: True if successful, False otherwise
        """
        if student_id not in self.students:
            print(f"❌ Student with ID '{student_id}' not found!")
            return False
        
        student_name = self.students[student_id].name
        del self.students[student_id]
        self.save_data()
        print(f"✅ Student '{student_name}' (ID: {student_id}) deleted successfully!")
        return True
    
    def get_student(self, student_id: str) -> Optional[Student]:
        """Get a student by ID"""
        return self.students.get(student_id)
    
    def list_students(self, sort_by: str = "name") -> List[Student]:
        """
        List all students with optional sorting
        
        Args:
            sort_by: Field to sort by ('name', 'student_id', 'grade')
        
        Returns:
            List of Student objects
        """
        students_list = list(self.students.values())
        
        if sort_by == "name":
            students_list.sort(key=lambda s: s.name.lower())
        elif sort_by == "student_id":
            students_list.sort(key=lambda s: s.student_id)
        elif sort_by == "grade":
            students_list.sort(key=lambda s: s.grade)
        
        return students_list
    
    def display_students(self, sort_by: str = "name") -> None:
        """Display all students in a formatted table"""
        students = self.list_students(sort_by)
        
        if not students:
            print("\n📭 No students found in the database.")
            return
        
        # Print header
        print("\n" + "=" * 100)
        print(f"{'ID':<15} {'Name':<30} {'Grade':<15} {'Created':<20} {'Updated':<20}")
        print("=" * 100)
        
        # Print each student
        for student in students:
            print(f"{student.student_id:<15} {student.name:<30} {student.grade:<15} "
                  f"{student.created_at:<20} {student.updated_at:<20}")
        
        print("=" * 100)
        print(f"📊 Total: {len(students)} student(s)")
        print("=" * 100 + "\n")
    
    def search_students(self, query: str) -> List[Student]:
        """
        Search students by name or ID
        
        Args:
            query: Search string
        
        Returns:
            List of matching students
        """
        query = query.lower()
        matches = [
            student for student in self.students.values()
            if query in student.name.lower() or query in student.student_id.lower()
        ]
        return matches
    
    def display_search_results(self, query: str) -> None:
        """Display search results in formatted table"""
        results = self.search_students(query)
        
        if not results:
            print(f"\n🔍 No results found for '{query}'")
            return
        
        print(f"\n🔍 Search results for '{query}':")
        print("=" * 80)
        print(f"{'ID':<15} {'Name':<30} {'Grade':<15}")
        print("=" * 80)
        for student in results:
            print(f"{student.student_id:<15} {student.name:<30} {student.grade:<15}")
        print("=" * 80)
        print(f"Found {len(results)} matching student(s)\n")
    
    def get_statistics(self) -> Dict:
        """Get statistics about the student database"""
        total = len(self.students)
        if total == 0:
            return {"total": 0}
        
        # Count grade distributions (simple implementation)
        grade_counts = {}
        for student in self.students.values():
            grade_counts[student.grade] = grade_counts.get(student.grade, 0) + 1
        
        return {
            "total": total,
            "grade_distribution": grade_counts
        }
    
    def display_statistics(self) -> None:
        """Display statistics in formatted output"""
        stats = self.get_statistics()
        
        print("\n📊 Database Statistics")
        print("=" * 50)
        print(f"Total Students: {stats['total']}")
        
        if stats['total'] > 0:
            print("\nGrade Distribution:")
            for grade, count in stats['grade_distribution'].items():
                percentage = (count / stats['total']) * 100
                print(f"  {grade}: {count} student(s) ({percentage:.1f}%)")
        print("=" * 50 + "\n")


class StudentManagementCLI:
    """Command-line interface for the Student Management System"""
    
    def __init__(self):
        self.manager = StudentManager()
        self.commands = {
            "1": ("Add Student", self.add_student),
            "2": ("View All Students", self.view_students),
            "3": ("Search Students", self.search_students),
            "4": ("Update Student", self.update_student),
            "5": ("Delete Student", self.delete_student),
            "6": ("View Statistics", self.view_statistics),
            "7": ("Save Data", self.save_data),
            "8": ("Exit", self.exit_app)
        }
    
    def add_student(self):
        """Add a new student"""
        print("\n📝 Add New Student")
        print("-" * 40)
        
        student_id = input("Enter Student ID: ").strip()
        name = input("Enter Student Name: ").strip()
        grade = input("Enter Student Grade: ").strip()
        
        self.manager.add_student(student_id, name, grade)
    
    def view_students(self):
        """View all students with sorting option"""
        print("\n👥 View All Students")
        print("-" * 40)
        print("Sort by:")
        print("  1. Name (default)")
        print("  2. ID")
        print("  3. Grade")
        
        choice = input("Enter your choice (1-3, press Enter for default): ").strip()
        
        sort_map = {"1": "name", "2": "student_id", "3": "grade"}
        sort_by = sort_map.get(choice, "name")
        
        self.manager.display_students(sort_by)
    
    def search_students(self):
        """Search for students"""
        print("\n🔍 Search Students")
        print("-" * 40)
        query = input("Enter name or ID to search: ").strip()
        
        if query:
            self.manager.display_search_results(query)
        else:
            print("❌ Please enter a search term.")
    
    def update_student(self):
        """Update a student's information"""
        print("\n✏️  Update Student")
        print("-" * 40)
        
        student_id = input("Enter Student ID to update: ").strip()
        
        if not student_id:
            print("❌ Student ID cannot be empty.")
            return
        
        student = self.manager.get_student(student_id)
        if not student:
            print(f"❌ Student with ID '{student_id}' not found!")
            return
        
        print(f"\nCurrent information:")
        print(f"  Name: {student.name}")
        print(f"  Grade: {student.grade}")
        print("\nLeave fields blank to keep current values.")
        
        name = input("Enter new name: ").strip()
        grade = input("Enter new grade: ").strip()
        
        self.manager.update_student(student_id, name if name else None, grade if grade else None)
    
    def delete_student(self):
        """Delete a student"""
        print("\n🗑️  Delete Student")
        print("-" * 40)
        
        student_id = input("Enter Student ID to delete: ").strip()
        
        if not student_id:
            print("❌ Student ID cannot be empty.")
            return
        
        student = self.manager.get_student(student_id)
        if not student:
            print(f"❌ Student with ID '{student_id}' not found!")
            return
        
        print(f"\n⚠️  Are you sure you want to delete the following student?")
        print(f"  ID: {student.student_id}")
        print(f"  Name: {student.name}")
        print(f"  Grade: {student.grade}")
        
        confirm = input("\nType 'YES' to confirm deletion: ").strip().upper()
        
        if confirm == "YES":
            self.manager.delete_student(student_id)
        else:
            print("❌ Deletion cancelled.")
    
    def view_statistics(self):
        """View database statistics"""
        self.manager.display_statistics()
    
    def save_data(self):
        """Manually save data"""
        self.manager.save_data()
    
    def exit_app(self):
        """Exit the application"""
        print("\n👋 Thank you for using Student Management System!")
        return True
    
    def display_menu(self):
        """Display the main menu"""
        print("\n" + "=" * 60)
        print("🎓 STUDENT MANAGEMENT SYSTEM")
        print("=" * 60)
        print("\nAvailable Commands:")
        for key, (description, _) in self.commands.items():
            print(f"  {key}. {description}")
        print("=" * 60)
    
    def run(self):
        """Run the CLI application"""
        print("\n🎓 Welcome to Student Management System!")
        print(f"📁 Data file: {self.manager.data_file}")
        
        while True:
            self.display_menu()
            choice = input("\nEnter your choice: ").strip()
            
            if choice in self.commands:
                command_name, command_func = self.commands[choice]
                result = command_func()
                if result:  # Exit command returns True
                    break
            else:
                print("❌ Invalid choice! Please select a number from 1 to 8.")
            
            input("\nPress Enter to continue...")  # Pause before showing menu again


def main():
    """Main entry point"""
    try:
        app = StudentManagementCLI()
        app.run()
    except KeyboardInterrupt:
        print("\n\n👋 Application terminated by user. Goodbye!")
    except Exception as e:
        print(f"\n❌ An unexpected error occurred: {e}")


if __name__ == "__main__":
    main()