from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from pyngrok import ngrok, conf

app = Flask(__name__)
app.secret_key = "secretkey123"  # for session & flash

# Database setup
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bookings.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Booking model
class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    address = db.Column(db.String(200), nullable=False)
    services = db.Column(db.String(500), nullable=False)
    time = db.Column(db.String(20), nullable=False)
    date = db.Column(db.String(20), nullable=False)

with app.app_context():
    db.create_all()

# ------------------ ROUTES ------------------

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/services")
def services():
    return render_template("services.html")

@app.route("/booking", methods=["GET", "POST"])
def booking():
    if request.method == "POST":
        name = request.form.get("name")
        phone = request.form.get("phone")
        address = request.form.get("address")
        services = request.form.getlist("services")
        date = request.form.get("date")
        time = request.form.get("time")
        
        services_str = ", ".join(services)
        new_booking = Booking(name=name, phone=phone, address=address, services=services_str, date=date, time=time)
        db.session.add(new_booking)
        db.session.commit()
        flash(f"Thank you {name}! Your booking for {services_str} on {date} at {time} is confirmed.")
        return redirect(url_for("booking"))
        
    return render_template("booking.html")

@app.route("/contact")
def contact():
    return render_template("contact.html")

@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if username == "admin" and password == "admin123":
            session['admin'] = True
            return redirect(url_for("admin"))
        else:
            flash("❌ Invalid credentials")
            return redirect(url_for("admin_login"))
    return render_template("admin_login.html")

@app.route("/admin")
def admin():
    if not session.get('admin'):
        flash("⚠️ You must login as admin to access this page.")
        return redirect(url_for("admin_login"))
    all_bookings = Booking.query.order_by(Booking.id.desc()).all()
    return render_template("admin.html", bookings=all_bookings)

@app.route("/delete/<int:booking_id>")
def delete_booking(booking_id):
    if not session.get('admin'):
        flash("⚠️ You must login as admin to perform this action.")
        return redirect(url_for("admin_login"))
    booking = Booking.query.get_or_404(booking_id)
    db.session.delete(booking)
    db.session.commit()
    flash(f"Booking ID {booking_id} deleted successfully!")
    return redirect(url_for("admin"))

@app.route("/admin-logout")
def admin_logout():
    session.pop('admin', None)
    flash("Logged out successfully!")
    return redirect(url_for("admin_login"))

# ------------------ NGROK SETUP ------------------
# Replace with your downloaded ngrok.exe path
conf.get_default().ngrok_path = r"C:\Users\TANYA\OneDrive\Desktop\ngrok.zip"
public_url = ngrok.connect(5000)
print("🌐 Public URL:", public_url)

# ------------------ RUN APP ------------------
  # Optional if you have free account
public_url = ngrok.connect(5000, bind_tls=True, ngrok_path=r"C:\Users\TANYA\OneDrive\Desktop\ngrok.zip")
print("Public URL:", public_url)
app.run()