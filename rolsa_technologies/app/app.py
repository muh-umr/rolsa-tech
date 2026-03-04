from flask import Flask, url_for, redirect, request, render_template, jsonify, flash
from datetime import datetime
from livereload import Server
from flask_login import LoginManager, logout_user, login_user, login_required, UserMixin, current_user
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from itsdangerous import URLSafeTimedSerializer
import requests 


app = Flask(__name__)



# Secret (keep this safe)
app.secret_key = '70ae88d75f12762c766c34bcda3c806953885c4f9313572c'
API_BASE = "https://api.carbonintensity.org.uk"


s = URLSafeTimedSerializer(app.secret_key)



# Configure SQLite database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///rolsa.db'
app.config['SQLALCHEMY_TRACE_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Set up flask login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# ------------------ MODELS ----------------------

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key = True)
    email = db.Column(db.String(150), unique=True, nullable=False)  
    name = db.Column(db.String(100), unique = True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False) # new filed for the password


    def set_password(self, password):
        """ Hash amd store the password"""
        self.password_hash = generate_password_hash(password, method='pbkdf2:sha256')

    def check_password(self, password):
        """Verify the given password against the hash """
        return check_password_hash(self.password_hash, password)
    

# ------------------ ENERGY USAGE MODEL ---------------------
class EnergyUsage(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    electricity_kwh = db.Column(db.Float, nullable=False, default=0)
    transport_km = db.Column(db.Float, nullable=False, default=0)
    gas_kg = db.Column(db.Float, nullable=False, default=0)
    timestamp = db.Column(db.DateTime, server_default=db.func.now())
    # This serialize() method converts an object's attributes into a JSON-friendly dictionary,
    # formatting the data and keeping only simple data types.

    def serialize(self):
        """ Return dictionary for JSON API """
        return { #<td>{{ a.date.strftime('%-d %B %Y') }}</td> on Windows, use %#d instead of %-d
            'date': self.timestamp.strftime('%d/%m/%Y') if self.timestamp else None,
            'electricity_kwh': self.electricity_kwh,
            'transport_km': self.transport_km,
            'gas_kg': self.gas_kg
        }
    

# ------------------ CARBON RECORD MODEL ---------------------
class CarbonRecord(db.Model):
    __tablename__ = 'carbon_record'
    id = db.Column(db.Integer, primary_key = True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    electricity = db.Column(db.Float)
    fuel = db.Column(db.Float)
    distance = db.Column(db.Float)
    has_solar= db.Column(db.Boolean)
    total_emissions = db.Column(db.Float)
    
    
# ------------------ Appointment MODEL ---------------------
class Appointment(db.Model):
    __tablename__ = 'appointment'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    service_type = db.Column(db.String)
    date = db.Column(db.Date)
    time = db.Column(db.Time)
    notes = db.Column(db.Text)





# ------------------ ENERGY DATA ROUTES ---------------------
@app.route('/submit_energy', methods =  ['POST'])
@login_required
def submit_energy():
    try:
        # support both JSON and form submissions
        data = request.get_json(silent=True) or request.form

        # validates and convert input values safely
        electricity_kwh = float(data.get('electricity_kwh', 0) or 0)
        transport_km = float(data.get('transport_km', 0) or 0)
        gas_kg = float(data.get('gas_kg', 0) or 0)
        

        # create a new EnergyUsage record
        usage = EnergyUsage(
            user_id=current_user.id,
            electricity_kwh=electricity_kwh,
            transport_km=transport_km,
            gas_kg=gas_kg

        )

        # save to database
        db.session.add(usage)
        db.session.commit()
        # jsonify is a Flask function that converts a Python dictionary into a JSON response. 201 means status okay client
        return jsonify({
            'status': 'success',
            'message': 'Energy data saved successfully'
            }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'message': str(e)
            }), 400
    


# ------------------ CARBON CALCULATOR ---------------------
@app.route('/calculate', methods=['POST'])
@login_required
def calculate():
    electricity = float(request.form['electricity'])
    fuel = float(request.form['fuel'])
    distance = float(request.form['distance'])
    has_solar = request.form.get('solar') == 'yes'

    # Emission factors
    electricity_factor = 0.92
    fuel_factor = 2.31
    driving_factor = 0.12

    # Calculate emissions
    electricity_emissions = electricity * electricity_factor
    fuel_emissions = fuel * fuel_factor
    driving_emissions = driving_factor * distance

    total_emissions = electricity_emissions + fuel_emissions + driving_emissions

    # Apply solar discount
    if has_solar:
        total_emissions *= 0.8

    try:
        # Save usage data into the EnergyUsage table
        usage = EnergyUsage(
            user_id=current_user.id,
            electricity_kwh=electricity,
            transport_km=distance,
            gas_kg=fuel
        )

        db.session.add(usage)

        # Save the carbon record
        record = CarbonRecord(
            user_id=current_user.id,
            electricity=electricity,
            fuel=fuel,
            distance=distance,
            has_solar=has_solar,
            total_emissions=total_emissions
        )

        db.session.add(record)
        db.session.commit()

    except Exception as e:
        db.session.rollback()
        print("Database error:", e)
        return redirect(url_for('calculator'))

    # Suggestions
    suggestions = []
    if not has_solar:
        suggestions.append("Install solar panels to reduce emissions")
    if fuel > 0:
        suggestions.append("Switch to an electric vehicle")
    suggestions.append("Use smart home systems to optimise energy use")

    return render_template(
        'results.html',
        total=round(total_emissions, 2),
        electricity_emissions=round(electricity_emissions, 2),
        fuel_emissions=round(fuel_emissions, 2),
        driving_emissions=round(driving_emissions, 2),
        suggestions=suggestions
    )


# ------------------ DASHBOARD ---------------------
@app.route('/dashboard')
@login_required
def dashboard():
    records = CarbonRecord.query.filter_by(user_id=current_user.id).all()
    labels = [f"Record {r.id}" for r in records]
    values = [r.total_emissions for r in records]

    return render_template(
        'dashboard.html',
        labels=labels,
        values=values,
        user =  current_user
    )


@app.route('/charts')
def charts():
    records = CarbonRecord.query.all()
    labels = [f"User {r.id}" for r in records]
    values = [r.total_emissions for r in records]
    return render_template('charts.html', labels=labels, values=values, user=current_user)




@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/success/<name>')


def success(name):
    return f"Hello, {name}"
 
@app.route('/')
# @login_required
def homepage():
    users = User.query.all()
    return render_template("index.html")



@app.route('/add_user', methods = ['POST'])
def add_user():
    """ Create the new user with password """
    email = request.form.get('email')
    name = request.form.get('name')
    password = request.form.get('password')

    if email and password:
        """ Check if user already exist """
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return render_template('index.html', users = User.query.all(), user = current_user, error = "User already exists.")
        
        new_user = User(name = name, email=email)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for('login'))
    return render_template('index.html', users = User.query.all(), user= current_user, error = "Name and Password required")




@app.route('/login', methods=['POST', 'GET'])
def login():
    if request.method == "POST":
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user)
            flash(f"Welcome,  {user.name or user.email}: ")
            

            next_page = request.args.get('next')
            return redirect(next_page)

        else:
            return render_template('login.html', error = "Invalid username or password")
        
    
    return render_template("login.html") 

# --------------------------------------------------------------------
@app.route('/logout')
# @login_required
def logout():
    logout_user()
    return redirect(url_for('homepage'))

@app.route('/our_services')
def services():
    return render_template("our_services.html")

@app.route('/our_products')
def products():
    return render_template("our_products.html")

@app.route('/tracking')
def tracking():
    return render_template("tracking.html")

@app.route('/help')
@login_required
def help():
    return render_template("support.html")



@app.route('/registration')
def registration():
    return render_template("registration.html")

@app.route('/contact_us')
def contact():
    return render_template("contact.html")

@app.route('/carbon_footprint')

def carb_footprint():
    return render_template("carbon_footprint.html")
 

@app.route('/calculator')
@login_required
def calculator():
    return render_template("calculator.html")
 
 
 
 
@app.route('/results')
@login_required
def results():
    # Fetch all CarbonRecord entries for the current user
    records = CarbonRecord.query.filter_by(user_id=current_user.id).order_by(CarbonRecord.id.desc()).first()
    
    
    if not records:
        flash("No calculation found")
        return redirect(url_for('calculator'))
        
        
    suggestions = []
    if not records.has_solar:
        suggestions.append("Install solar panel to reduce emissions")
    if records.fuel >0:
        suggestions.append("Switch to an electric vehicle")
        
    suggestions.append("Use smart home systems to optimise energy")
    
    # Emission factors
    electricity_factor = 0.92
    fuel_factor = 2.31
    driving_factor = 0.12
    
    # Calculate emission record

    electricity_emissions = records.electricity * electricity_factor
    fuel_emissions = records.fuel * fuel_factor
    driving_emissions =  records.distance * driving_factor

    total_emissions = electricity_emissions + fuel_emissions + driving_emissions
    
    if records.has_solar:
        total_emissions *=0.8
        
        

    return render_template(
        'results.html',
        total=round(total_emissions, 2),
        electricity_emissions=round(electricity_emissions, 2),
        fuel_emissions=round(fuel_emissions, 2),
        driving_emissions=round(driving_emissions, 2),
        suggestions=suggestions
    )

 


@app.route('/schedule', methods = ['POST', 'GET'])
@login_required
def schedule():
    if request.method == 'POST':
    
        service_type = request.form.get('service')
        date_str = request.form.get('date')   
        time_str = request.form.get('time')
        notes = request.form.get('message')
        
        try:
        # Hanlde both possible inputs formats safely
            if '-' in date_str:
                date_obj = datetime.strptime(date_str.strip(), '%Y-%m-%d').date()
            else:
                date_obj = datetime.strptime(date_str.strip(), '%d/%m/%Y').date()
    

            time_obj = datetime.strptime(time_str.strip(), '%H:%M').time()

        
        except(ValueError, AttributeError):
            flash("Invalid date or time format")
            return redirect(url_for('schedule'))
        
        print(f"Service: {service_type}, Date: {date_str}, Time: {time_str}, Notes: {notes}") #test
    
        new_appointment = Appointment(
            user_id=current_user.id,
            service_type=service_type,
            date=date_obj,
            time=time_obj,
            notes=notes
            
        
    )
        db.session.add(new_appointment)
        db.session.commit()
        flash("Appointment scheduled successfully!")
        return redirect(url_for('dashboard'))
     # If request is GET, show the form
    return render_template('appointment.html')

        
        
        
@app.route('/forgot', methods = ["GET", "POST"])
def forgot():
    if request.method=="POST":
        email = request.form["email"]
        token = s.dumps(email)
        link = f"http://localhost:6700/reset/{token}"
    
        print(link)
        return "Check your email"
    return '''<form method="post">
      <input type="email" name="email" required>
      <button>Send reset link</button>
    </form>'''
        
        
@app.route("/reset/<token>", methods=["GET", "POST"])
def reset(token):
    try:
        email = s.loads(token, max_age=3600)
    except:
        return "Link expired"

    if request.method == "POST":
        password = request.form["password"]
        hashed = generate_password_hash(password)
        # save hashed password to database
        return "Password updated"
       
        
        
@app.route("/api/v1/live-carbon", methods = ["GET"])
def live_carbon():
    # get query param for datatime/date
    date = request.args.get("date")
    endpoint = f"/intensity/date/{date}" if date else "/intensity"
    
    
    resp = requests.get(f"{API_BASE}{endpoint}")
    
    if resp.status_code != 200:
        return jsonify({"error": "Failed to fetch data"}),  500
    
    
    raw = resp.json()["data"]
    
    labels = []
    values = []
    
    for item in raw:
        labels.append(item["from"][00:00]) #HH:MM
        values.append(item["intensity"]["actual"] or item["intensity"]["forecast"])
        
    return jsonify({
        "unit": "gCO2e/kWh",
        "labels": labels,
        "values": values,
        "soruce": "UK National Grid Carbon Intensity API"
    })







@app.route('/test')
def test():
    return render_template('test.html')

@app.route('/our_policy')
def our_policy():
    return render_template('our_policy.html')


if __name__ == '__main__':
    with app.app_context():
       db.create_all()
    app.run(debug=True, port=6700)
