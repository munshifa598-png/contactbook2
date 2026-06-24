# Contact Book Application

A beginner-friendly Flask web application with MongoDB integration for managing contacts.

## Features

- ✅ **Add New Contact** - Create new contacts with name, phone, email, and address
- 📋 **View All Contacts** - Display all contacts in a table format
- 🔍 **Search Contact** - Search contacts by name (case-insensitive)
- ⭐ **Add to Favorites** - Mark important contacts as favorites
- ⭐ **View Favorites** - View all favorite contacts
- ✏️ **Edit Contact** - Update contact information
- 🗑️ **Delete Contact** - Remove contacts from the database
- 📊 **Action Logs** - Track all actions performed in the application

## Tech Stack

- **Backend**: Flask (Python web framework)
- **Database**: MongoDB (NoSQL database)
- **Database Driver**: PyMongo
- **Frontend**: HTML, CSS (Responsive design)

## Database Collections

The application uses 5 MongoDB collections:

1. **contacts** - Stores contact information
   - contact_id (ObjectId)
   - name (string)
   - phone (string)
   - email (string)
   - address (string)
   - created_at (datetime)

2. **groups** - Store contact groups (for future use)
   - group_id (ObjectId)
   - group_name (string)

3. **favorites** - Store favorite contact references
   - favorite_id (ObjectId)
   - contact_id (ObjectId)
   - added_at (datetime)

4. **users** - Store user credentials (for future use)
   - user_id (ObjectId)
   - username (string)
   - password (string)

5. **logs** - Store action logs for tracking
   - log_id (ObjectId)
   - action (string)
   - date_time (datetime)

## Installation & Setup

### Prerequisites
- Python 3.7 or higher installed
- MongoDB Server running locally (port 27017)
- pip (Python package manager)

### Step 1: Clone/Setup the Project
```bash
cd contactbk
```

### Step 2: Create a Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Ensure MongoDB is Running
Make sure MongoDB is running on `localhost:27017`

```bash
# Windows (if installed)
mongod

# macOS/Linux (if installed via Homebrew)
brew services start mongodb-community
```

### Step 5: Run the Flask Application
```bash
python app.py
```

The application will start at `http://127.0.0.1:5000`

## Routes Overview

| Route | Method | Description |
|-------|--------|-------------|
| `/` | GET | Homepage with statistics |
| `/add_contact` | GET, POST | Add new contact form and submission |
| `/contacts` | GET | View all contacts in table format |
| `/search` | GET, POST | Search contacts by name |
| `/favorites` | GET | View all favorite contacts |
| `/add_favorite/<contact_id>` | GET | Add contact to favorites |
| `/remove_favorite/<contact_id>` | GET | Remove contact from favorites |
| `/edit_contact/<contact_id>` | GET, POST | Edit contact information |
| `/delete_contact/<contact_id>` | GET | Delete a contact |

## Folder Structure

```
contactbk/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── templates/            # HTML templates folder
    ├── index.html        # Homepage
    ├── add_contact.html  # Add contact form
    ├── contacts.html     # View all contacts
    ├── search.html       # Search contacts
    ├── favorites.html    # View favorites
    ├── edit_contact.html # Edit contact form
    ├── 404.html          # 404 error page
    └── 500.html          # 500 error page
```

## Usage Guide

### 1. Adding a Contact
1. Click "➕ Add Contact" on the homepage
2. Fill in the contact details (Name and Phone are required)
3. Click "✅ Add Contact" to save

### 2. Viewing All Contacts
1. Click "📋 View Contacts" on the homepage
2. All contacts are displayed in a table format
3. Use action buttons to Edit, Add to Favorites, or Delete

### 3. Searching for Contacts
1. Click "🔍 Search Contact" on the homepage
2. Enter the contact name (partial matches work)
3. View matching results in the table

### 4. Managing Favorites
1. From the contacts table, click "⭐ Add to Fav" button
2. Click "⭐ Favorites" to view all favorite contacts
3. Click "🗑️ Remove" to remove from favorites

### 5. Editing a Contact
1. Click "✏️ Edit" button next to the contact
2. Update the information
3. Click "✅ Update Contact" to save changes

### 6. Deleting a Contact
1. Click "🗑️ Delete" button next to the contact
2. Confirm the deletion
3. The contact and associated favorites will be removed

## MongoDB Connection

The application connects to MongoDB using:
```python
MongoClient("mongodb://localhost:27017/")
```

Database name: `contact_book`

## Features Explanation

### 1. **Add New Contact**
- Accepts: Name (required), Phone (required), Email (optional), Address (optional)
- Validation: Prevents empty name and phone fields
- Success: Redirects to contacts list

### 2. **View All Contacts**
- Displays all contacts in a responsive table
- Shows: Name, Phone, Email, Address
- Actions: Edit, Add to Favorites, Delete
- Empty state: Shows message when no contacts exist

### 3. **Search Contact**
- Case-insensitive search
- Uses MongoDB regex for pattern matching
- Shows: Number of results found
- Supports: Partial name matching

### 4. **Add to Favorites**
- Prevents duplicate entries
- Stores contact_id reference
- Logs the action

### 5. **View Favorites**
- Displays favorite contacts with special styling
- Shows star icon and "Favorite" badge
- Actions: Edit, Remove from Favorites
- Empty state: Suggests adding contacts to favorites

## Error Handling

- **404 Error**: Displayed when a page is not found
- **500 Error**: Displayed when a server error occurs
- **Validation**: Form validation for required fields
- **Database Errors**: Caught and displayed to user

## Logging

The application logs the following actions to the `logs` collection:
- Added contact
- Searched for contact
- Added contact to favorites
- Removed contact from favorites
- Deleted contact
- Updated contact

Each log entry contains:
- action (string): Description of the action
- date_time (timestamp): When the action occurred

## Security Notes

⚠️ **Important**: This is a beginner-friendly application for learning purposes.

For production use, implement:
- User authentication and authorization
- Password hashing
- Input validation and sanitization
- CSRF protection
- Rate limiting
- HTTPS/SSL encryption
- MongoDB authentication
- Input type validation

## Troubleshooting

### MongoDB Connection Error
```
✗ Connection failed: [Error Message]
```
**Solution**: Ensure MongoDB is running on localhost:27017

### Port Already in Use
```
The port 5000 is already in use
```
**Solution**: Change the port in app.py or kill the process using port 5000

### Template Not Found Error
**Solution**: Ensure all template files are in the `templates/` folder

### Import Errors
```
ModuleNotFoundError: No module named 'flask'
```
**Solution**: Install dependencies using `pip install -r requirements.txt`

## Future Enhancements

- User authentication and login system
- Contact grouping and categories
- Contact import/export (CSV, vCard)
- Contact photo/avatar support
- Advanced search filters
- Contact notes/comments
- Call/Email history logging
- Data backup and restore
- Mobile responsive improvements
- Dark mode theme

## License

This is a learning project. Feel free to modify and enhance it!

## Author

Created for educational purposes - Contact Book Application with Flask & MongoDB

## Team Members
- MUNSHIFA K
- LINA RAHIMAN
- MINHA ASHRAF

---

**Made with ❤️ for learning Python and MongoDB**
