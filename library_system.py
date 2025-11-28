import json
import os
from datetime import datetime

# --- Configuration ---
# File to permanently store book data
DATA_FILE = 'library_data.json'
# --- End Configuration ---

## 📚 1. The Book Class (OOP Principle)
class Book:
    """Represents a single book in the library."""
    
    def __init__(self, book_id, title, author, year_published, 
                 availability='Available', borrower_name='', date_borrowed=''):
        """Initializes a new Book object."""
        self.book_id = str(book_id).strip()
        self.title = title.strip()
        self.author = author.strip()
        self.year_published = str(year_published).strip()
        self.availability = availability
        self.borrower_name = borrower_name
        self.date_borrowed = date_borrowed

    def to_dict(self):
        """Returns the book's attributes as a dictionary for JSON storage."""
        return {
            "book_id": self.book_id,
            "title": self.title,
            "author": self.author,
            "year_published": self.year_published,
            "availability": self.availability,
            "borrower_name": self.borrower_name,
            "date_borrowed": self.date_borrowed
        }

    def __str__(self):
        """Returns a formatted string representation of the book."""
        return (f"ID: {self.book_id} | Title: {self.title} | Author: {self.author} | "
                f"Year: {self.year_published} | Status: {self.availability}")

## 🏛️ 2. The Library Class (Logic and File Handling)
class Library:
    """Manages the collection of books and handles file I/O."""

    def __init__(self):
        """Initializes the library and loads data from file."""
        self.books = self.load_books()

    def load_books(self):
        """Loads book data from the JSON file."""
        if not os.path.exists(DATA_FILE):
            print(f"INFO: Data file '{DATA_FILE}' not found. Starting with an empty library.")
            return {}
        try:
            with open(DATA_FILE, 'r') as f:
                data = json.load(f)
                # Convert the loaded dictionaries back into Book objects
                books = {}
                for book_id, book_data in data.items():
                    books[book_id] = Book(**book_data)
                return books
        except json.JSONDecodeError:
            print("ERROR: Could not decode JSON data. File might be corrupt. Starting empty.")
            return {}
        except Exception as e:
            print(f"ERROR: An unexpected error occurred while loading data: {e}. Starting empty.")
            return {}

    def save_books(self):
        """Saves the current state of the books to the JSON file."""
        try:
            # Convert Book objects back into dictionaries before saving
            data_to_save = {book_id: book.to_dict() for book_id, book in self.books.items()}
            with open(DATA_FILE, 'w') as f:
                json.dump(data_to_save, f, indent=4)
        except Exception as e:
            print(f"FATAL ERROR: Could not save data to file {DATA_FILE}: {e}")

    # --- System Requirement 1: ADD BOOK RECORD ---
    def add_book(self, book_id, title, author, year_published):
        """Adds a new book record."""
        if book_id in self.books:
            print(f"\n🚫 ERROR: Book ID '{book_id}' already exists. Book not added.")
            return

        try:
            # Simple validation for year
            int(year_published) 
            new_book = Book(book_id, title, author, year_published)
            self.books[new_book.book_id] = new_book
            self.save_books()
            print(f"\n✅ SUCCESS: Book '{new_book.title}' added with ID: {new_book.book_id}")
        except ValueError:
            print("\n🚫 ERROR: Year Published must be a valid number.")
        except Exception as e:
            print(f"\n🚫 ERROR: Could not add book due to an unexpected error: {e}")

    # --- System Requirement 2: VIEW ALL BOOKS ---
    def view_all_books(self):
        """Displays all saved books in a formatted table."""
        if not self.books:
            print("\n📚 The library is currently empty.")
            return

        print("\n" + "="*80)
        print("                 📖 ROCKVIEW UNIVERSITY LIBRARY BOOK COLLECTION 📖")
        print("="*80)
        
        # Define column widths
        ID_W, TITLE_W, AUTHOR_W, YEAR_W, STATUS_W, BORROWER_W = 10, 30, 20, 6, 10, 15
        
        header = (f"{'ID':<{ID_W}}{'TITLE':<{TITLE_W}}{'AUTHOR':<{AUTHOR_W}}{'YEAR':<{YEAR_W}}"
                  f"{'STATUS':<{STATUS_W}}{'BORROWER/DATE':<{BORROWER_W}}")
        print(header)
        print("-" * 121)

        for book in self.books.values():
            borrow_info = f"{book.borrower_name} ({book.date_borrowed})" if book.borrower_name else "N/A"
            
            # Truncate borrower info if too long
            if len(borrow_info) > BORROWER_W:
                borrow_info = borrow_info[:BORROWER_W-3] + "..."
                
            row = (f"{book.book_id:<{ID_W}}{book.title:<{TITLE_W}}{book.author:<{AUTHOR_W}}"
                   f"{book.year_published:<{YEAR_W}}{book.availability:<{STATUS_W}}"
                   f"{borrow_info:<{BORROWER_W}}")
            print(row)
        print("="*121)

    # --- Helper Method for Search, Borrow, Return, Delete ---
    def find_book(self, identifier):
        """Finds a book by ID or title (partial or full match)."""
        identifier = identifier.strip().lower()
        
        # 1. Search by exact ID
        if identifier in self.books:
            return self.books[identifier]

        # 2. Search by partial or full Title match
        matches = [book for book in self.books.values() 
                   if identifier in book.title.lower()]
        
        if len(matches) == 1:
            return matches[0]
        elif len(matches) > 1:
            print(f"\n⚠️ Multiple matches found for '{identifier}'. Please be more specific or use the Book ID.")
            return None
        else:
            return None

    # --- System Requirement 3: SEARCH BOOK BY ID OR TITLE ---
    def search_book(self, identifier):
        """Searches for a book and displays its details."""
        book = self.find_book(identifier)
        if book:
            print("\n--- Book Found ---")
            print(f"Book ID: {book.book_id}")
            print(f"Title: {book.title}")
            print(f"Author: {book.author}")
            print(f"Year Published: {book.year_published}")
            print(f"Availability Status: **{book.availability}**")
            if book.availability == 'Borrowed':
                print(f"Borrowed by: {book.borrower_name} on {book.date_borrowed}")
            print("------------------")
        else:
            print(f"\n❌ ERROR: Book with ID or Title containing '{identifier}' not found.")

    # --- System Requirement 4: BORROW BOOK ---
    def borrow_book(self, identifier, borrower_name):
        """Changes book status to 'Borrowed' and records borrower details."""
        book = self.find_book(identifier)
        if not book:
            print(f"\n❌ ERROR: Book not found with ID or Title containing '{identifier}'.")
            return

        if book.availability == 'Available':
            book.availability = 'Borrowed'
            book.borrower_name = borrower_name.strip()
            # Get current date in a simple format
            book.date_borrowed = datetime.now().strftime("%Y-%m-%d") 
            self.save_books()
            print(f"\n🎉 SUCCESS: '{book.title}' (ID: {book.book_id}) has been borrowed by {book.borrower_name}.")
        else:
            print(f"\n⚠️ WARNING: '{book.title}' (ID: {book.book_id}) is already **{book.availability}**.")
            if book.borrower_name:
                print(f"   Currently held by: {book.borrower_name} since {book.date_borrowed}.")

    # --- System Requirement 5: RETURN BOOK ---
    def return_book(self, identifier):
        """Updates book status back to 'Available' and clears borrower details."""
        book = self.find_book(identifier)
        if not book:
            print(f"\n❌ ERROR: Book not found with ID or Title containing '{identifier}'.")
            return

        if book.availability == 'Borrowed':
            # Update book details
            book.availability = 'Available'
            borrower = book.borrower_name
            book.borrower_name = ''
            book.date_borrowed = ''
            self.save_books()
            print(f"\n🥳 SUCCESS: '{book.title}' (ID: {book.book_id}) has been returned and is now **Available**.")
            if borrower:
                print(f"   Original borrower: {borrower}.")
        else:
            print(f"\n⚠️ WARNING: '{book.title}' (ID: {book.book_id}) is already **Available**.")

    # --- System Requirement 6: DELETE BOOK (BONUS FEATURE) ---
    def delete_book(self, identifier):
        """Deletes a book record by ID or title."""
        book_to_delete = self.find_book(identifier)
        if not book_to_delete:
            print(f"\n❌ ERROR: Book not found with ID or Title containing '{identifier}'.")
            return

        # Double check before deleting
        confirm = input(f"Are you sure you want to delete '{book_to_delete.title}' (ID: {book_to_delete.book_id})? (y/n): ").lower().strip()
        if confirm == 'y':
            del self.books[book_to_delete.book_id]
            self.save_books()
            print(f"\n🗑️ SUCCESS: Book '{book_to_delete.title}' has been permanently deleted.")
        else:
            print("\nAction cancelled. Book record was NOT deleted.")

# --- Helper Functions for Menu Input ---

def get_string_input(prompt):
    """Gets non-empty string input."""
    while True:
        user_input = input(prompt).strip()
        if user_input:
            return user_input
        print("Input cannot be empty. Please try again.")

def get_int_input(prompt):
    """Gets integer input with error handling."""
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("Invalid input. Please enter a number.")

## 🖥️ 3. Main Program and Menu (Optional Frontend)
def main():
    """Main function to run the Library Management System."""
    library = Library()

    while True:
        print("\n" + "="*40)
        print("==== 🏛️ ROCKVIEW LIBRARY MANAGEMENT SYSTEM ====")
        print("="*40)
        print("1. Add Book")
        print("2. View All Books")
        print("3. Search Book")
        print("4. Borrow Book")
        print("5. Return Book")
        print("6. Exit")
        print("-"*40)
        
        # Input handling for menu choice (Rule 5: try/except)
        try:
            choice = get_int_input("Enter your choice: ")
        except:
            # get_int_input handles non-integer input, so this catch is mainly for unexpected errors
            choice = -1 

        if choice == 1:
            print("\n--- Add New Book ---")
            book_id = get_string_input("Enter Book ID (e.g., RVU001): ")
            title = get_string_input("Enter Title: ")
            author = get_string_input("Enter Author: ")
            year_published = get_string_input("Enter Year Published (e.g., 2023): ")
            library.add_book(book_id, title, author, year_published)

        elif choice == 2:
            library.view_all_books()

        elif choice == 3:
            identifier = get_string_input("\nEnter Book ID or Title/Keyword to search: ")
            library.search_book(identifier)

        elif choice == 4:
            identifier = get_string_input("\nEnter Book ID or Title/Keyword to borrow: ")
            borrower_name = get_string_input("Enter Borrower's Name: ")
            library.borrow_book(identifier, borrower_name)

        elif choice == 5:
            identifier = get_string_input("\nEnter Book ID or Title/Keyword to return: ")
            library.return_book(identifier)

        elif choice == 6:
            print("\n👋 Exiting the Library Management System. see you next time bye!")
            break

        else:
            print("\n❌ Invalid choice. Please select an option between 1 and 6.")

# This ensures the main function only runs when the script is executed directly
if __name__ == "__main__":
    main()
