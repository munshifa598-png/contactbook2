from flask import Flask, render_template, request, redirect, url_for
from pymongo import MongoClient
from datetime import datetime
from bson.objectid import ObjectId

# Initialize Flask app
app = Flask(__name__)

# MongoDB connection
try:
    client = MongoClient("mongodb://localhost:27017/")
    db = client["contact_book"]
    
    # Create collections if they don't exist
    collections = [
        "contacts",
        "groups",
        "favorites",
        "call_history",
        "reminders",
        "logs",
        "users",
        "counters"
    ]
    for collection_name in collections:
        if collection_name not in db.list_collection_names():
            db.create_collection(collection_name)
    
    print("✓ Connected to MongoDB successfully!")
except Exception as e:
    print(f"✗ Connection failed: {e}")

# Get collections
contacts_col = db["contacts"]
groups_col = db["groups"]
favorites_col = db["favorites"]
call_history_col = db["call_history"]
reminders_col = db["reminders"]
users_col = db["users"]
logs_col = db["logs"]
counters_col = db["counters"]

# Initialize counters if not exist
counter_types = ["contactid", "groupid", "reminderid", "callid"]
for counter_type in counter_types:
    if not counters_col.find_one({"_id": counter_type}):
        counters_col.insert_one({"_id": counter_type, "seq": 0})

# Create unique indexes for primary keys
try:
    contacts_col.create_index("contactid", unique=True)
    groups_col.create_index("groupid", unique=True)
    reminders_col.create_index("reminderid", unique=True)
    call_history_col.create_index("callid", unique=True)
    print("✓ Indexes created successfully!")
except Exception as e:
    print(f"Index creation warning: {e}")
call_history_col = db["call_history"]
reminders_col = db["reminders"]
users_col = db["users"]
logs_col = db["logs"]
counters_col = db["counters"]


def get_next_id(counter_type):
    """Get next ID for a counter type"""
    counter = counters_col.find_one_and_update(
        {"_id": counter_type},
        {"$inc": {"seq": 1}},
        return_document=True
    )
    return counter["seq"]


# Create unique indexes for primary keys
try:
    # Assign IDs to existing documents if they don't have them
    for doc in contacts_col.find({"contactid": {"$exists": False}}):
        contacts_col.update_one({"_id": doc["_id"]}, {"$set": {"contactid": get_next_id("contactid")}})
    
    for doc in groups_col.find({"groupid": {"$exists": False}}):
        groups_col.update_one({"_id": doc["_id"]}, {"$set": {"groupid": get_next_id("groupid")}})
    
    for doc in reminders_col.find({"reminderid": {"$exists": False}}):
        reminders_col.update_one({"_id": doc["_id"]}, {"$set": {"reminderid": get_next_id("reminderid")}})
    
    for doc in call_history_col.find({"callid": {"$exists": False}}):
        call_history_col.update_one({"_id": doc["_id"]}, {"$set": {"callid": get_next_id("callid")}})
    
    # For favorites, if they have contact_id, convert to using contactid as _id
    for fav in favorites_col.find():
        if "contact_id" in fav:
            contact = contacts_col.find_one({"_id": fav["contact_id"]})
            if contact and "contactid" in contact:
                # Create new favorite with contactid as _id
                new_fav = {"_id": contact["contactid"], "added_at": fav.get("added_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))}
                favorites_col.insert_one(new_fav)
            favorites_col.delete_one({"_id": fav["_id"]})
    
    contacts_col.create_index("contactid", unique=True)
    groups_col.create_index("groupid", unique=True)
    reminders_col.create_index("reminderid", unique=True)
    call_history_col.create_index("callid", unique=True)
    print("✓ Indexes created successfully!")
except Exception as e:
    print(f"Index creation warning: {e}")


# Helper function to log actions
def log_action(action):
    """Log user actions to the logs collection"""
    log_entry = {
        "action": action,
        "date_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    logs_col.insert_one(log_entry)


# ============== ROUTES ==============

@app.route("/")
def homepage():
    """Display homepage with statistics"""
    contact_count = contacts_col.count_documents({})
    favorite_count = favorites_col.count_documents({})
    return render_template("index.html", contact_count=contact_count, favorite_count=favorite_count)


@app.route("/add_contact", methods=["GET", "POST"])
def add_contact():
    """Add a new contact"""
    if request.method == "POST":
        try:
            # Get form data
            name = request.form.get("name")
            phone = request.form.get("phone")
            email = request.form.get("email")
            address = request.form.get("address")
            
            # Validate required fields
            if not name or not phone:
                return render_template("add_contact.html", error="Name and Phone are required!")
            
            # Create contact document
            contact = {
                "contactid": get_next_id("contactid"),
                "name": name,
                "phone": phone,
                "email": email,
                "address": address,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            # Insert into database
            result = contacts_col.insert_one(contact)
            log_action(f"Added contact: {name}")
            
            # After adding a contact, return to the homepage
            return redirect(url_for("homepage"))
        except Exception as e:
            return render_template("add_contact.html", error=f"Error: {str(e)}")
    
    return render_template("add_contact.html")


@app.route("/contacts")
def view_contacts():
    """View all contacts in table format"""
    try:
        all_contacts = list(contacts_col.find())
        return render_template("contacts.html", contacts=all_contacts)
    except Exception as e:
        return render_template("contacts.html", contacts=[], error=f"Error: {str(e)}")


@app.route("/search", methods=["GET", "POST"])
def search_contact():
    """Search contact by name"""
    search_results = []
    search_query = ""
    
    if request.method == "POST":
        search_query = request.form.get("search")
        
        if search_query:
            try:
                # Search by name (case-insensitive)
                search_results = list(contacts_col.find({
                    "name": {"$regex": search_query, "$options": "i"}
                }))
                log_action(f"Searched for: {search_query}")
            except Exception as e:
                return render_template("search.html", error=f"Error: {str(e)}")
    
    return render_template("search.html", 
                         results=search_results, 
                         search_query=search_query)


@app.route("/add_favorite/<contact_id>")
def add_favorite(contact_id):
    """Add contact to favorites"""
    try:
        # Get the contact to find its contactid
        contact = contacts_col.find_one({"_id": ObjectId(contact_id)})
        if not contact:
            return redirect(url_for("view_contacts"))
        
        contactid = contact["contactid"]
        
        # Check if already in favorites
        existing = favorites_col.find_one({"_id": contactid})
        
        if not existing:
            favorite = {
                "_id": contactid,
                "added_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            favorites_col.insert_one(favorite)
            log_action(f"Added contact to favorites: {contact_id}")
        
        return redirect(url_for("view_contacts"))
    except Exception as e:
        print(f"Error adding to favorites: {e}")
        return redirect(url_for("view_contacts"))


@app.route("/remove_favorite/<contact_id>")
def remove_favorite(contact_id):
    """Remove contact from favorites"""
    try:
        # Get the contact to find its contactid
        contact = contacts_col.find_one({"_id": ObjectId(contact_id)})
        if contact:
            contactid = contact["contactid"]
            favorites_col.delete_one({"_id": contactid})
            log_action(f"Removed contact from favorites: {contact_id}")
        return redirect(url_for("view_favorites"))
    except Exception as e:
        print(f"Error removing from favorites: {e}")
        return redirect(url_for("view_favorites"))


@app.route("/favorites")
def view_favorites():
    """View favorite contacts"""
    try:
        # Get all favorite contact IDs (now _id is contactid)
        favorites = list(favorites_col.find())
        favorite_contactids = [fav["_id"] for fav in favorites]
        
        # Get contact details for each favorite
        favorite_contacts = []
        for contactid in favorite_contactids:
            contact = contacts_col.find_one({"contactid": contactid})
            if contact:
                favorite_contacts.append(contact)
        
        return render_template("favorites.html", contacts=favorite_contacts)
    except Exception as e:
        return render_template("favorites.html", contacts=[], error=f"Error: {str(e)}")


@app.route("/delete_contact/<contact_id>")
def delete_contact(contact_id):
    """Delete a contact"""
    try:
        # Get contact name for logging
        contact = contacts_col.find_one({"_id": ObjectId(contact_id)})
        
        # Delete from contacts
        contacts_col.delete_one({"_id": ObjectId(contact_id)})
        
        # Remove from favorites if exists (using contactid as _id)
        if contact:
            contactid = contact.get("contactid")
            if contactid:
                favorites_col.delete_one({"_id": contactid})
            log_action(f"Deleted contact: {contact['name']}")
        
        return redirect(url_for("view_contacts"))
    except Exception as e:
        print(f"Error deleting contact: {e}")
        return redirect(url_for("view_contacts"))


@app.route("/edit_contact/<contact_id>", methods=["GET", "POST"])
def edit_contact(contact_id):
    """Edit an existing contact"""
    try:
        if request.method == "POST":
            # Update contact
            contact_data = {
                "name": request.form.get("name"),
                "phone": request.form.get("phone"),
                "email": request.form.get("email"),
                "address": request.form.get("address")
            }
            
            contacts_col.update_one(
                {"_id": ObjectId(contact_id)},
                {"$set": contact_data}
            )
            log_action(f"Updated contact: {contact_data['name']}")
            
            return redirect(url_for("view_contacts"))
        else:
            # Display edit form
            contact = contacts_col.find_one({"_id": ObjectId(contact_id)})
            return render_template("edit_contact.html", contact=contact)
    except Exception as e:
        print(f"Error editing contact: {e}")
        return redirect(url_for("view_contacts"))


# ============== GROUPS ROUTES ==============

@app.route("/groups")
def view_groups():
    """View all groups"""
    try:
        all_groups = list(groups_col.find())
        return render_template("groups.html", groups=all_groups)
    except Exception as e:
        return render_template("groups.html", groups=[], error=f"Error: {str(e)}")


@app.route("/add_group", methods=["GET", "POST"])
def add_group():
    """Add a new group"""
    if request.method == "POST":
        try:
            group_name = request.form.get("group_name")
            
            if not group_name:
                return render_template("add_group.html", error="Group name is required!")
            
            group = {
                "groupid": get_next_id("groupid"),
                "group_name": group_name,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            result = groups_col.insert_one(group)
            log_action(f"Added group: {group_name}")
            
            return redirect(url_for("view_groups"))
        except Exception as e:
            return render_template("add_group.html", error=f"Error: {str(e)}")
    
    return render_template("add_group.html")


@app.route("/delete_group/<group_id>")
def delete_group(group_id):
    """Delete a group"""
    try:
        group = groups_col.find_one({"_id": ObjectId(group_id)})
        groups_col.delete_one({"_id": ObjectId(group_id)})
        
        if group:
            log_action(f"Deleted group: {group['group_name']}")
        
        return redirect(url_for("view_groups"))
    except Exception as e:
        print(f"Error deleting group: {e}")
        return redirect(url_for("view_groups"))


@app.route("/manage_group_members/<group_id>", methods=["GET", "POST"])
def manage_group_members(group_id):
    """Manage members in a group"""
    try:
        group = groups_col.find_one({"_id": ObjectId(group_id)})
        
        if not group:
            return redirect(url_for("view_groups"))
        
        # Get all contacts
        all_contacts = list(contacts_col.find())
        
        # Get current group members
        members = group.get("members", [])
        
        if request.method == "POST":
            selected_contacts = request.form.getlist("contacts")
            
            # Convert string IDs to ObjectId
            member_ids = [ObjectId(contact_id) for contact_id in selected_contacts]
            
            # Update group with new members
            groups_col.update_one(
                {"_id": ObjectId(group_id)},
                {"$set": {"members": member_ids}}
            )
            
            log_action(f"Updated group members for: {group['group_name']}")
            return redirect(url_for("view_groups"))
        
        # For display, get full member details
        member_contacts = []
        for member_id in members:
            contact = contacts_col.find_one({"_id": member_id})
            if contact:
                member_contacts.append(contact)
        
        return render_template("manage_group_members.html", 
                             group=group, 
                             all_contacts=all_contacts,
                             member_contacts=member_contacts,
                             members=members)
    except Exception as e:
        print(f"Error managing group members: {e}")
        return redirect(url_for("view_groups"))


@app.route("/remove_contact_from_group/<group_id>/<contact_id>")
def remove_contact_from_group(group_id, contact_id):
    """Remove a contact from a group"""
    try:
        groups_col.update_one(
            {"_id": ObjectId(group_id)},
            {"$pull": {"members": ObjectId(contact_id)}}
        )
        log_action(f"Removed contact from group")
        return redirect(url_for("manage_group_members", group_id=group_id))
    except Exception as e:
        print(f"Error removing contact from group: {e}")
        return redirect(url_for("view_groups"))


# ============== LOGS ROUTES ==============

@app.route("/logs")
def view_logs():
    """View all action logs"""
    try:
        # Get logs in reverse order (newest first)
        all_logs = list(logs_col.find().sort("_id", -1).limit(100))
        return render_template("logs.html", logs=all_logs)
    except Exception as e:
        return render_template("logs.html", logs=[], error=f"Error: {str(e)}")


@app.route("/clear_logs")
def clear_logs():
    """Clear all logs"""
    try:
        logs_col.delete_many({})
        return redirect(url_for("view_logs"))
    except Exception as e:
        print(f"Error clearing logs: {e}")
        return redirect(url_for("view_logs"))


# ============== CALL HISTORY ROUTES ==============

@app.route("/call_history")
def view_call_history():
    """View call history"""
    try:
        history = list(call_history_col.find().sort("_id", -1).limit(200))
        # Add contact info to each entry
        for entry in history:
            contact = contacts_col.find_one({"_id": entry.get("contact_id")})
            entry["contact_name"] = contact["name"] if contact else "Unknown"
        return render_template("call_history.html", history=history)
    except Exception as e:
        return render_template("call_history.html", history=[], error=f"Error: {str(e)}")


@app.route("/add_call/<contact_id>", methods=["GET", "POST"])
def add_call(contact_id):
    """Add a call history entry for a contact"""
    contact = contacts_col.find_one({"_id": ObjectId(contact_id)})
    if not contact:
        return redirect(url_for("view_contacts"))

    if request.method == "POST":
        call_type = request.form.get("call_type")
        notes = request.form.get("notes")
        timestamp = request.form.get("timestamp")

        if not call_type or not timestamp:
            return render_template("add_call.html", contact=contact, error="Type and date/time are required.")

        entry = {
            "callid": get_next_id("callid"),
            "contact_id": ObjectId(contact_id),
            "call_type": call_type,
            "notes": notes,
            "timestamp": timestamp,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        call_history_col.insert_one(entry)
        log_action(f"Logged call for: {contact['name']}")
        return redirect(url_for("view_call_history"))

    return render_template("add_call.html", contact=contact)


# ============== REMINDERS ROUTES ==============

@app.route("/reminders")
def view_reminders():
    """View all reminders"""
    try:
        reminders = list(reminders_col.find().sort("remind_at", 1).limit(200))
        # Add contact info
        for r in reminders:
            contact = contacts_col.find_one({"_id": r.get("contact_id")})
            r["contact_name"] = contact["name"] if contact else "(No contact)"
        return render_template("reminders.html", reminders=reminders)
    except Exception as e:
        return render_template("reminders.html", reminders=[], error=f"Error: {str(e)}")


@app.route("/add_reminder", methods=["GET", "POST"])
def add_reminder():
    """Create a new reminder"""
    contact_id = request.args.get("contact_id")
    contact = None
    if contact_id:
        contact = contacts_col.find_one({"_id": ObjectId(contact_id)})

    if request.method == "POST":
        remind_at = request.form.get("remind_at")
        message = request.form.get("message")
        reminder_type = request.form.get("reminder_type")
        contact_id_form = request.form.get("contact_id")

        if not remind_at or not message:
            return render_template("add_reminder.html", contact=contact, error="Date/time and message are required.")

        reminder = {
            "reminderid": get_next_id("reminderid"),
            "contact_id": ObjectId(contact_id_form) if contact_id_form else None,
            "reminder_type": reminder_type,
            "message": message,
            "remind_at": remind_at,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "completed": False
        }
        reminders_col.insert_one(reminder)
        log_action(f"Created reminder: {message}")
        return redirect(url_for("view_reminders"))

    all_contacts = list(contacts_col.find())
    return render_template("add_reminder.html", contact=contact, contacts=all_contacts)


@app.route("/complete_reminder/<reminder_id>")
def complete_reminder(reminder_id):
    """Mark a reminder as completed"""
    try:
        reminders_col.update_one({"_id": ObjectId(reminder_id)}, {"$set": {"completed": True}})
        log_action("Completed a reminder")
        return redirect(url_for("view_reminders"))
    except Exception as e:
        print(f"Error completing reminder: {e}")
        return redirect(url_for("view_reminders"))


@app.route("/delete_reminder/<reminder_id>")
def delete_reminder(reminder_id):
    """Delete a reminder"""
    try:
        reminders_col.delete_one({"_id": ObjectId(reminder_id)})
        log_action("Deleted a reminder")
        return redirect(url_for("view_reminders"))
    except Exception as e:
        print(f"Error deleting reminder: {e}")
        return redirect(url_for("view_reminders"))


# ============== USERS ROUTES ==============

@app.route("/users")
def view_users():
    """View all users"""
    try:
        all_users = list(users_col.find())
        # Don't show passwords in the view
        for user in all_users:
            user['password'] = '••••••••'
        return render_template("users.html", users=all_users)
    except Exception as e:
        return render_template("users.html", users=[], error=f"Error: {str(e)}")


@app.route("/add_user", methods=["GET", "POST"])
def add_user():
    """Add a new user"""
    if request.method == "POST":
        try:
            username = request.form.get("username")
            password = request.form.get("password")
            
            if not username or not password:
                return render_template("add_user.html", error="Username and Password are required!")
            
            # Check if user already exists
            existing_user = users_col.find_one({"username": username})
            if existing_user:
                return render_template("add_user.html", error="Username already exists!")
            
            user = {
                "username": username,
                "password": password,  # In production, use hashing!
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            result = users_col.insert_one(user)
            log_action(f"Added user: {username}")
            
            return redirect(url_for("view_users"))
        except Exception as e:
            return render_template("add_user.html", error=f"Error: {str(e)}")
    
    return render_template("add_user.html")


@app.route("/delete_user/<user_id>")
def delete_user(user_id):
    """Delete a user"""
    try:
        user = users_col.find_one({"_id": ObjectId(user_id)})
        users_col.delete_one({"_id": ObjectId(user_id)})
        
        if user:
            log_action(f"Deleted user: {user['username']}")
        
        return redirect(url_for("view_users"))
    except Exception as e:
        print(f"Error deleting user: {e}")
        return redirect(url_for("view_users"))


# Error handling
@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404


@app.errorhandler(500)
def internal_error(e):
    return render_template("500.html"), 500


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
