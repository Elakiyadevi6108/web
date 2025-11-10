import os
from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory, session
from flask_babel import Babel, gettext as _
from flask_login import LoginManager, login_user, login_required, logout_user
from flask_bcrypt import Bcrypt
from pymongo import MongoClient
from werkzeug.utils import secure_filename
from app_forms import LoginForm, SignupForm
from models import User
from dotenv import load_dotenv

# ---------------- Setup ----------------
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret')
app.config['MONGO_URI'] = os.getenv('MONGO_URI')
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads')
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg'}
app.config['BABEL_DEFAULT_LOCALE'] = 'en'

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# MongoDB
mongo = MongoClient(app.config['MONGO_URI'])
db = mongo.get_default_database()
users_col = db['users']
plants_col = db['plants']

# Extensions
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
babel = Babel(app)

# ---------------- 🌐 MULTI-LANGUAGE SUPPORT ----------------
LANGUAGES = {
    'en': 'English',
    'ta': 'தமிழ்',
    'hi': 'हिंदी'
}

@app.route('/set_language/<lang>')
def set_language(lang):
    if lang in LANGUAGES.keys():
        session['lang'] = lang
        flash(_('Language changed successfully!'))
    else:
        flash(_('Invalid language selected'))
    return redirect(request.referrer or url_for('index'))



# ---------------- Dummy Data (with Tamil Nadu Plants) ----------------
plant_diseases = {
    # 🌿 Common Houseplants
    "snake_plant": {
        "name": "Snake Plant (Sansevieria)",
        "common_diseases": {
            "root_rot": {
                "name": "Root Rot",
                "symptoms": "Yellowing leaves, soft roots, wilting.",
                "treatment": "Remove affected roots, reduce watering, use well-draining soil."
            },
            "leaf_spot": {
                "name": "Leaf Spot",
                "symptoms": "Brown or black spots on leaves.",
                "treatment": "Remove infected leaves, avoid wetting leaves, apply fungicide if severe."
            }
        }
    },
    "peace_lily": {
        "name": "Peace Lily (Spathiphyllum)",
        "common_diseases": {
            "leaf_blight": {
                "name": "Leaf Blight",
                "symptoms": "Yellowing leaves with brown tips or edges.",
                "treatment": "Remove damaged leaves, improve air circulation, avoid overwatering."
            },
            "root_rot": {
                "name": "Root Rot",
                "symptoms": "Mushy roots, drooping leaves, yellowing.",
                "treatment": "Let soil dry out, repot in fresh soil, remove rotten roots."
            }
        }
    },
    "money_plant": {
        "name": "Money Plant (Pachira aquatica / Lucky Bamboo)",
        "common_diseases": {
            "leaf_spot": {
                "name": "Leaf Spot",
                "symptoms": "Brown or yellow spots on leaves.",
                "treatment": "Remove infected leaves, maintain proper water level, avoid over-fertilizing."
            },
            "root_rot": {
                "name": "Root Rot",
                "symptoms": "Soft, blackened roots; wilting leaves.",
                "treatment": "Change water if hydroponic, trim rotten roots, allow soil to dry slightly."
            }
        }
    },

    # 🌾 Tamil Nadu Common Plants
    "tulsi": {
        "name": "Tulsi (Holy Basil)",
        "common_diseases": {
            "leaf_spot": {
                "name": "Leaf Spot Disease",
                "symptoms": "Brown circular spots on leaves; reduced aroma.",
                "treatment": "Use neem oil spray and avoid overhead watering."
            },
            "powdery_mildew": {
                "name": "Powdery Mildew",
                "symptoms": "White powdery coating on leaves.",
                "treatment": "Spray baking soda solution or sulfur fungicide."
            }
        }
    },
    "banana": {
        "name": "Banana Plant",
        "common_diseases": {
            "panama_wilt": {
                "name": "Panama Wilt",
                "symptoms": "Yellowing of older leaves, wilting, splitting of pseudostem.",
                "treatment": "Use disease-free suckers, improve drainage, use resistant varieties."
            },
            "sigatoka_leaf_spot": {
                "name": "Sigatoka Leaf Spot",
                "symptoms": "Dark streaks that become spots; reduced yield.",
                "treatment": "Remove infected leaves and apply Mancozeb spray."
            }
        }
    },
    "jasmine": {
        "name": "Jasmine (Malligai)",
        "common_diseases": {
            "leaf_blight": {
                "name": "Leaf Blight",
                "symptoms": "Leaves dry from the tip downward, yellow and curl.",
                "treatment": "Spray with copper oxychloride or neem oil."
            },
            "root_rot": {
                "name": "Root Rot",
                "symptoms": "Stunted growth, yellow leaves, rotting roots.",
                "treatment": "Improve soil drainage, remove affected plants."
            }
        }
    },
    "curry_leaf": {
        "name": "Curry Leaf (Kariveppilai)",
        "common_diseases": {
            "sooty_mold": {
                "name": "Sooty Mold",
                "symptoms": "Black powdery coating on leaves due to honeydew from pests.",
                "treatment": "Spray neem oil and control aphids or whiteflies."
            },
            "leaf_spot": {
                "name": "Leaf Spot",
                "symptoms": "Small brown circular lesions on leaves.",
                "treatment": "Spray copper-based fungicides and prune infected parts."
            }
        }
    },
    "mango": {
        "name": "Mango (Mangifera indica)",
        "common_diseases": {
            "anthracnose": {
                "name": "Anthracnose",
                "symptoms": "Black lesions on flowers, fruits, and leaves.",
                "treatment": "Spray with copper fungicides and destroy infected parts."
            },
            "powdery_mildew": {
                "name": "Powdery Mildew",
                "symptoms": "White powder on inflorescence and young fruits.",
                "treatment": "Apply wettable sulfur and maintain orchard hygiene."
            }
        }
    },
    "coconut": {
        "name": "Coconut Tree",
        "common_diseases": {
            "bud_rot": {
                "name": "Bud Rot",
                "symptoms": "Yellowing and rotting of young leaves; foul smell.",
                "treatment": "Apply Bordeaux mixture and remove infected palms."
            },
            "leaf_spot": {
                "name": "Leaf Spot",
                "symptoms": "Circular brown spots on leaves, sometimes with gray center.",
                "treatment": "Spray copper oxychloride at 0.25% concentration."
            }
        }
    }
}


# ---------------- Helpers ----------------
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@login_manager.user_loader
def load_user(user_id):
    data = users_col.find_one({'_id': user_id})
    if not data:
        return None
    return User.from_dict(data)

# Dummy disease detection
def detect_disease(image_path):
    query = os.path.basename(image_path).rsplit(".", 1)[0].lower()
    for plant_key, plant_data in plant_diseases.items():
        for disease_key, disease_info in plant_data.get('common_diseases', {}).items():
            if disease_key in query:
                return disease_info
    return {
        "name": query.replace("_", " ").title(),
        "symptoms": "Drying of leaves, decay of leaves, etc.",
        "treatment": "Water plants properly, keep in correct sunlight, etc."
    }

# ---------------- Routes ----------------
@app.route('/')
def index():
    return render_template('index.html', languages=LANGUAGES)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    form = SignupForm()
    if form.validate_on_submit():
        existing = users_col.find_one({'_id': form.email.data})
        if existing:
            flash(_('Email already registered'))
            return redirect(url_for('signup'))
        pw_hash = bcrypt.generate_password_hash(form.password.data).decode()
        user_doc = {
            '_id': form.email.data,
            'email': form.email.data,
            'password': pw_hash,
            'name': form.name.data,
            'locale': form.locale.data or 'en'
        }
        users_col.insert_one(user_doc)
        flash(_('Signup successful - please login'))
        return redirect(url_for('login'))
    return render_template('signup.html', form=form, languages=LANGUAGES)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user_doc = users_col.find_one({'_id': form.email.data})
        if user_doc and bcrypt.check_password_hash(user_doc['password'], form.password.data):
            user = User.from_dict(user_doc)
            login_user(user)
            flash(_('Logged in successfully'))
            return redirect(url_for('dashboard'))
        flash(_('Invalid credentials'))
    return render_template('login.html', form=form, languages=LANGUAGES)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash(_('Logged out'))
    return redirect(url_for('index'))

@app.route("/dashboard", methods=["GET", "POST"])
@login_required
def dashboard():
    image = query = disease_info = google_link = None
    if request.method == "POST":
        file = request.files.get('plant_image')
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            image = filepath
            disease_info = detect_disease(filepath)
            query = disease_info['name']
    return render_template('dashboard.html',
                           image=image,
                           query=query,
                           disease=disease_info,
                           languages=LANGUAGES)

@app.route('/diseases')
def diseases():
    return render_template('diseases.html', diseases=plant_diseases, languages=LANGUAGES)

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# ---------------- Run ----------------
if __name__ == '__main__':
    app.run(debug=True, use_reloader=False)

