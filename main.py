from flask import Flask, render_template, request, redirect, url_for, session
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import numpy as np
from flask import Flask, flash, request, redirect, url_for, render_template
from werkzeug.utils import secure_filename
import numpy as np
from flask_material import Material
from flask_mysqldb import MySQL
import MySQLdb.cursors
import re


app = Flask(__name__)


# Change this to your secret key (can be anything, it's for extra protection)
app.secret_key = '1a2b3c4d5e'
Material(app)

# Enter your database connection details below
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root'
app.config['MYSQL_DB'] = 'crop'
app.secret_key="dont tell any one"

# Intialize MySQL
mysql = MySQL(app)

@app.route('/')
def index():
    return render_template("login.html")


@app.route('/',methods=['GET', 'POST'])
def login():
    print("cllllllllllllllllllllllllll")
    msg = ''
    # Check if "username" and "password" POST requests exist (user submitted form)
    if request.method == 'POST' and 'username' in request.form and 'password' in request.form:
        # Create variables for easy access
        username = request.form['username']
        password = request.form['password']
        
        # Check if account exists using MySQL
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM account WHERE username = %s AND password = %s', (username, password))
        # Fetch one record and return result
        account = cursor.fetchone()
        print("accountttt",account)
                # If account exists in accounts table in out database
        if account:
            # Create session data, we can access this data in other routes
            session['loggedin'] = True
            session['id'] = account['id']
            session['username'] = account['username']
            # Redirect to home page
            return render_template('index.html')
        else:
            # Account doesnt exist or username/password incorrect
            msg = 'Incorrect username/password!'
    return render_template('login.html', msg=msg)

# http://localhost:5000/pythinlogin/register - this will be the registration page, we need to use both GET and POST requests
@app.route('/register', methods=['GET', 'POST'])
def register():
    # Output message if something goes wrong...
    msg = ''
    # Check if "username", "password" and "email" POST requests exist (user submitted form)
    if request.method == 'POST' and 'username' in request.form and 'password' in request.form and 'email' in request.form:
        # Create variables for easy access
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
                # Check if account exists using MySQL
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM account WHERE username = %s', (username,))
        account = cursor.fetchone()
        # If account exists show error and validation checks
        if account:
            msg = 'Account already exists!'
        elif not re.match(r'[^@]+@[^@]+\.[^@]+', email):
            msg = 'Invalid email address!'
        elif not re.match(r'[A-Za-z0-9]+', username):
            msg = 'Username must contain only characters and numbers!'
        elif not username or not password or not email:
            msg = 'Please fill out the form!'
        else:
            # Account doesnt exists and the form data is valid, now insert new account into accounts table
            cursor.execute('INSERT INTO account VALUES (NULL, %s, %s, %s)', (username, password, email))
            mysql.connection.commit()
            msg = 'You have successfully registered!'
    elif request.method == 'POST':
        # Form is empty... (no POST data)
        msg = 'Please fill out the form!'
    # Show registration form with message (if any)
    return render_template('register.html', msg=msg)


# http://localhost:5000/pythinlogin/home - this will be the home page, only accessible for loggedin users
@app.route('/home')
def home():
    return render_template('index.html')
    # User is not loggedin redirect to login page

@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/yield1')
def yield1():
    return render_template('recommendation.html')

@app.route('/logout')
def logout():
    return render_template("login.html")


@app.route("/predict", methods = ["GET", "POST"])
def predict():
    if request.method == "POST":
        
        # Region
        ctype = float(request.form["ctype"])
        
        # nitrogen
        nitrogen = float(request.form["nitrogen"])
        
        # phosphurus
        phosphurus = float(request.form["phosphurus"])
        
        # pottasium
        pottasium = float(request.form["pottasium"])
        
        # pH
        pH = float(request.form["pH"])
        
        # Temperature
        Temperature = float(request.form["Temperature"])


        # Humidity
        Humidity = float(request.form["Humidity"])

        Rainfall = float(request.form["Rainfall"])

        sample_data = [ctype,nitrogen,phosphurus,pottasium,pH,Temperature,Humidity,Rainfall]
        clean_data = [float(i) for i in sample_data]
        ex1 = np.array(clean_data).reshape(1,-1)


        df=pd.read_csv(r"datafile (1).csv")
        df=df.drop(columns=["Year","Region"],axis=1)

        df=df.replace(['T Narasipura','Nanjangud','Hunsur','K R Nagara','Rice','wheat','bajra','cotton','coconut','blackgram','banana','tur','jowar','ragi','sunflower','jasmine','ginger','sugarcane','groundnut','tomato','maize','chilli','mango'],[0,1,2,3,0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18])
        features = df[['Area','N','P ','K','Temperature', 'Humidity', 'pH', 'Rainfall']]
        target = df['crop']
        labels = df['crop']


        
        from sklearn.model_selection import train_test_split
        Xtrain, Xtest, Ytrain, Ytest = train_test_split(features,target,test_size = 0.2,random_state =2)
        clf=RandomForestClassifier()
        clf.fit(Xtrain,Ytrain)

        pred=clf.predict(ex1)

        print("Prediction=",pred)

        if pred==0:
             result="Rice"
        elif pred==1:
             result="wheat"
        elif pred==2:
             result="bajra"
        elif pred==3:
             result="cotton"
        elif pred==4:
             result="coconut"
        elif pred==5:
             result="blackgram"               
        elif pred==6:
             result="banana"
        elif pred==7:
             result="tur"  
        elif pred==8:
             result="jowar"  
        elif pred==9:
             result="ragi" 

        elif pred==10:
             result="sunflower"
        elif pred==11:
             result="jasmine"
        elif pred==12:
             result="ginger"
        elif pred==13:
             result="sugarcane"

        elif pred==14:
             result="groundnut"               
        elif pred==15:
             result="tomato"
        elif pred==16:
             result="maize"  
        elif pred==17:
             result="chilli" 
        else:
             result="mango"  
					
					
        return render_template('recommendation.html',prediction_text=result, res=1)

        
@app.route('/display/<filename>')
def display_image(filename):
	#print('display_image filename: ' + filename)
	return redirect(url_for('static', filename='uploads/' + filename), code=301)

    
if __name__ =='__main__':
	app.run()
