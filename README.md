# Secure Orphanage Helping Hands

A comprehensive web application that connects orphanages with donors and volunteers through a secure platform.

## Technology Stack

- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Backend**: Python Flask
- **Database**: MySQL
- **Security**: Password hashing, Session management

## Features

### User Roles
- **Admin**: System administration, orphanage approval, user management
- **Orphanage**: Post requirements, manage donations, coordinate volunteers
- **Donor**: Browse requests, make donations, track contribution history
- **Volunteer**: Register skills, apply for opportunities, track service hours

### Key Features
- Secure authentication system
- Password hashing with Werkzeug
- Role-based access control
- Donation tracking and management
- Volunteer coordination system
- Feedback and rating system
- Real-time notifications
- Responsive design for all devices

## Project Structure

```
Secure Orphanage Helping Hands/
├── app.py                          # Main Flask application
├── requirements.txt                # Python dependencies
├── config/
│   └── config.py                   # Configuration settings
├── database/
│   └── schema.sql                  # MySQL database schema
├── app/
│   ├── templates/
│   │   ├── common/                 # Shared templates
│   │   │   ├── base.html
│   │   │   ├── index.html
│   │   │   └── login.html
│   │   ├── admin/                  # Admin templates
│   │   │   ├── dashboard.html
│   │   │   └── orphanages.html
│   │   ├── orphanage/              # Orphanage templates
│   │   │   ├── dashboard.html
│   │   │   └── register.html
│   │   ├── donor/                  # Donor templates
│   │   │   ├── dashboard.html
│   │   │   └── register.html
│   │   └── volunteer/              # Volunteer templates
│   │       ├── dashboard.html
│   │       └── register.html
│   └── static/
│       ├── css/
│       │   └── style.css           # Custom styles
│       ├── js/
│       │   └── main.js             # JavaScript functionality
│       └── images/                 # Image assets
└── README.md                       # This file
```

## Installation

### Prerequisites
- Python 3.8+
- MySQL 5.7+ or 8.0+
- pip (Python package manager)

### Step 1: Database Setup

1. Create a MySQL database:
```sql
CREATE DATABASE orphanage_helping_hands;
```

2. Import the database schema:
```bash
mysql -u username -p orphanage_helping_hands < database/schema.sql
```

### Step 2: Python Environment Setup

1. Create a virtual environment:
```bash
python -m venv venv
```

2. Activate the virtual environment:
```bash
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

### Step 3: Configuration

1. Update database configuration in `config/config.py`:
```python
def get_db_config():
    return {
        'host': 'localhost',
        'user': 'your_mysql_username',
        'password': 'your_mysql_password',
        'database': 'orphanage_helping_hands',
        'port': '3306'
    }
```

2. Set up environment variables (optional):
```bash
# Windows
set DB_HOST=localhost
set DB_USER=your_username
set DB_PASSWORD=your_password
set DB_NAME=orphanage_helping_hands

# macOS/Linux
export DB_HOST=localhost
export DB_USER=your_username
export DB_PASSWORD=your_password
export DB_NAME=orphanage_helping_hands
```

### Step 4: Run the Application

1. Start the Flask development server:
```bash
python app.py
```

2. Open your browser and navigate to:
```
http://localhost:5000
```

## Default Admin Account

- **Username**: admin
- **Password**: admin123

⚠️ **Important**: Change the default admin password after first login for security.

## Database Schema

The application uses the following main tables:

- **admin**: System administrators
- **orphanage**: Orphanage information and registration
- **donor**: Donor profiles and information
- **volunteer**: Volunteer profiles and skills
- **request**: Orphanage needs and requirements
- **donation**: Donation records and tracking
- **volunteer_registration**: Volunteer applications
- **feedback**: User feedback and ratings
- **notification**: System notifications

## Security Features

- Password hashing using Werkzeug
- Session-based authentication
- Role-based access control
- SQL injection prevention
- XSS protection
- CSRF protection (Flask-WTF recommended for production)

## API Endpoints

### Authentication
- `GET /` - Home page
- `GET/POST /login` - User login
- `GET /logout` - User logout

### Registration
- `GET/POST /orphanage/register` - Orphanage registration
- `GET/POST /donor/register` - Donor registration
- `GET/POST /volunteer/register` - Volunteer registration

### Dashboards
- `GET /dashboard` - Redirect to user-specific dashboard
- `GET /admin/dashboard` - Admin dashboard
- `GET /admin/orphanages` - Manage orphanages
- `GET /orphanage/dashboard` - Orphanage dashboard
- `GET /donor/dashboard` - Donor dashboard
- `GET /volunteer/dashboard` - Volunteer dashboard

### Admin Actions
- `GET /admin/approve_orphanage/<id>` - Approve orphanage
- `GET /admin/reject_orphanage/<id>` - Reject orphanage

## Development

### Adding New Features

1. **Backend Routes**: Add new routes in `app.py`
2. **Database**: Modify `database/schema.sql` for new tables
3. **Templates**: Create new HTML templates in appropriate folders
4. **Styles**: Add CSS rules in `app/static/css/style.css`
5. **JavaScript**: Add functionality in `app/static/js/main.js`

### Testing

The application includes basic form validation and error handling. For production deployment:

1. Add comprehensive unit tests
2. Set up automated testing pipeline
3. Perform security audits
4. Load testing for scalability

## Deployment

### Production Considerations

1. **Security**:
   - Use HTTPS
   - Set strong secret keys
   - Enable CSRF protection
   - Regular security updates

2. **Database**:
   - Use connection pooling
   - Regular backups
   - Performance optimization

3. **Web Server**:
   - Use production WSGI server (Gunicorn, uWSGI)
   - Reverse proxy (Nginx)
   - Load balancing

### Environment Variables

For production, use environment variables for sensitive data:

```bash
export SECRET_KEY='your-secret-key'
export DB_HOST='your-db-host'
export DB_USER='your-db-user'
export DB_PASSWORD='your-db-password'
export DB_NAME='orphanage_helping_hands'
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Support

For issues and questions:

1. Check the documentation
2. Review the database schema
3. Test with different user roles
4. Check browser console for JavaScript errors

## License

This project is open source and available under the MIT License.

## Acknowledgments

- Bootstrap for responsive design
- Flask for web framework
- MySQL for database
- Font Awesome for icons
- All contributors and volunteers who help make this project possible

---

**Note**: This is a demonstration project. For production use, ensure proper security measures, testing, and compliance with data protection regulations.
