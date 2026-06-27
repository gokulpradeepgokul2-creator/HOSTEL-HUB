from flask import Flask, render_template, request, redirect, url_for, session, flash
from datetime import datetime
import secrets

app = Flask(__name__)

# Secret key for session management and flash messages
app.secret_key = secrets.token_hex(16)

# In-memory database for hostels
HOSTELS = [
    {
        'id': 1,
        'name': 'Pinecrest Student Living',
        'location': 'Downtown, Near University Campus',
        'available_rooms': 5,
        'price': 450,
        'description': 'A premium, modern living space for students looking for comfort and convenience. Pinecrest offers fully-furnished rooms with study desks, an active community lounge, high-speed Wi-Fi, and 24/7 security. Located just a short walk from the university library.',
        'image': 'pinecrest.png',
        'amenities': ['High-Speed Wi-Fi', 'Fitness Center', 'Laundry Facility', 'Study Rooms', '24/7 Security'],
        'room_type': 'Single / Shared'
    },
    {
        'id': 2,
        'name': 'Oakridge Residence',
        'location': 'University District',
        'available_rooms': 3,
        'price': 550,
        'description': 'Oakridge Residence provides an upscale living environment tailored for academic success. Enjoy peaceful surroundings, quiet study pods, a premium dining area, and spacious rooms with private bathrooms. Designed with modern architecture and premium fittings.',
        'image': 'oakridge.png',
        'amenities': ['Private Bathroom', 'Meal Plan Included', 'Housekeeping', 'Recreation Room', 'Bicycle Storage'],
        'room_type': 'Single Suite'
    },
    {
        'id': 3,
        'name': 'Lakeside Haven',
        'location': 'Westlake Campus Area',
        'available_rooms': 8,
        'price': 380,
        'description': 'Nestled by the water, Lakeside Haven combines affordability with a refreshing natural environment. It is the perfect budget-friendly option for students who enjoy peaceful lake views, open outdoor seating, cozy communal kitchens, and weekend group activities.',
        'image': 'lakeside.png',
        'amenities': ['Lake View', 'Shared Kitchen', 'Outdoor Courtyard', 'Wi-Fi', 'Social Events'],
        'room_type': 'Shared (2-4 beds)'
    },
    {
        'id': 4,
        'name': 'Summit View Loft',
        'location': 'North Heights Skyline',
        'available_rooms': 2,
        'price': 600,
        'description': 'Experience luxury hostel living at Summit View Loft. Situated on a high ridge overlooking the city, this loft-style residence features double-height ceilings, top-tier study workspaces, a panoramic roof garden, and highly secure card-key access.',
        'image': 'summit.png',
        'amenities': ['Roof Garden', 'Air Conditioning', 'Keyless Card Access', 'Co-working Space', 'In-unit Laundry'],
        'room_type': 'Premium Loft'
    }
]

# In-memory storage for bookings
BOOKINGS = []

# Helper function to find a hostel by ID
def find_hostel(hostel_id):
    for hostel in HOSTELS:
        if hostel['id'] == hostel_id:
            return hostel
    return None

# Route: Home Page
@app.route('/')
def index():
    return render_template('index.html', hostels=HOSTELS)

# Route: Hostel Details Page
@app.route('/hostel/<int:hostel_id>')
def hostel_details(hostel_id):
    hostel = find_hostel(hostel_id)
    if not hostel:
        flash('Hostel not found!', 'error')
        return redirect(url_for('index'))
    return render_template('details.html', hostel=hostel)

# Route: Booking Form Page
@app.route('/book', methods=['GET', 'POST'])
def book_hostel():
    if request.method == 'POST':
        # Retrieve form data
        student_name = request.form.get('student_name', '').strip()
        mobile_number = request.form.get('mobile_number', '').strip()
        email = request.form.get('email', '').strip()
        check_in_date = request.form.get('check_in_date', '').strip()
        hostel_id_str = request.form.get('hostel_id', '').strip()

        # Basic Form Validation
        if not (student_name and mobile_number and email and check_in_date and hostel_id_str):
            flash('All fields are required!', 'error')
            return redirect(url_for('book_hostel', hostel_id=hostel_id_str))

        try:
            hostel_id = int(hostel_id_str)
        except ValueError:
            flash('Invalid hostel selection.', 'error')
            return redirect(url_for('book_hostel'))

        hostel = find_hostel(hostel_id)
        if not hostel:
            flash('Selected hostel does not exist.', 'error')
            return redirect(url_for('book_hostel'))

        # Check room availability
        if hostel['available_rooms'] <= 0:
            flash(f'Sorry, {hostel["name"]} is fully booked!', 'error')
            return redirect(url_for('book_hostel', hostel_id=hostel_id))

        # Decrement available rooms
        hostel['available_rooms'] -= 1

        # Generate unique Booking Reference
        booking_ref = f"HB-{1000 + len(BOOKINGS) + 1}"

        # Create booking record
        new_booking = {
            'booking_ref': booking_ref,
            'student_name': student_name,
            'mobile_number': mobile_number,
            'email': email,
            'check_in_date': check_in_date,
            'hostel_name': hostel['name'],
            'hostel_id': hostel['id'],
            'price': hostel['price'],
            'location': hostel['location'],
            'booked_at': datetime.now().strftime('%Y-%m-%d %H:%M')
        }

        # Save booking in-memory
        BOOKINGS.append(new_booking)

        # Store latest booking details in session for the success page
        session['latest_booking'] = new_booking

        # Redirect to Success page
        return redirect(url_for('booking_success'))

    # GET Request: check if a specific hostel was pre-selected
    selected_hostel_id = request.args.get('hostel_id', type=int)
    
    return render_template('book.html', hostels=HOSTELS, selected_hostel_id=selected_hostel_id)

# Route: Booking Success Page
@app.route('/success')
def booking_success():
    # Retrieve details from session
    booking = session.get('latest_booking')
    if not booking:
        # If no recent booking in session, redirect to home
        return redirect(url_for('index'))
    
    # Render template and clear the session flag so refresh doesn't hold it indefinitely (optional, but let's keep it for display)
    return render_template('success.html', booking=booking)

# Route: View All Bookings Page
@app.route('/bookings')
def view_bookings():
    return render_template('bookings.html', bookings=BOOKINGS)

# Simple custom filter to format price
@app.template_filter('currency')
def currency_filter(val):
    return f"${val:,.2f}"

if __name__ == '__main__':
    # Running Flask app on localhost, port 5000 with debug enabled
    app.run(host='127.0.0.1', port=5000, debug=True)
