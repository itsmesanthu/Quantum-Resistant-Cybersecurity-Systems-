from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import os
import base64
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from PIL import Image
import numpy as np
import io
from database import init_db, get_db  # Removed User import
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key")  # Change this in production
app.config['DATABASE'] = 'quantum_security.db'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Create upload folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize database
init_db(app)

# Helper functions for padding and unpadding
def pad(data, block_size=16):
    padding = block_size - len(data) % block_size
    return data + bytes([padding] * padding)

def unpad(data):
    padding = data[-1]
    return data[:-padding]

# Encrypt data using SM4 (AES in ECB mode for simplicity)
def sm4_encrypt(data, key):
    cipher = AES.new(key, AES.MODE_ECB)
    return cipher.encrypt(pad(data))

# Decrypt data using SM4
def sm4_decrypt(data, key):
    cipher = AES.new(key, AES.MODE_ECB)
    return unpad(cipher.decrypt(data))

# Image Steganography Functions
def embed_image_in_image(carrier_image_path, hidden_image_path, output_image_path, encrypted_key):
    carrier_img = Image.open(carrier_image_path).convert('RGB')
    hidden_img = Image.open(hidden_image_path).convert('RGB')

    hidden_img_bytes = io.BytesIO()
    hidden_img.save(hidden_img_bytes, format='PNG')
    hidden_data = hidden_img_bytes.getvalue()

    key = base64.b64decode(encrypted_key)
    encrypted_data = sm4_encrypt(hidden_data, key)

    carrier_data = np.array(carrier_img).flatten()
    data_length = len(encrypted_data)
    metadata = data_length.to_bytes(4, 'big')
    combined_data = metadata + encrypted_data

    if len(combined_data) * 8 > len(carrier_data):
        raise ValueError("Hidden image data is too large to fit in the carrier image.")

    for i, byte in enumerate(combined_data):
        for bit_pos in range(8):
            bit = (byte >> (7 - bit_pos)) & 0x01
            carrier_data[i * 8 + bit_pos] = (carrier_data[i * 8 + bit_pos] & 0xFE) | bit

    new_carrier_data = carrier_data.reshape(np.array(carrier_img).shape)
    new_carrier_img = Image.fromarray(new_carrier_data, 'RGB')
    new_carrier_img.save(output_image_path)

def extract_image_from_image(encrypted_image_path, encrypted_key):
    carrier_img = Image.open(encrypted_image_path)
    carrier_data = np.array(carrier_img).flatten()

    metadata_bits = []
    for i in range(32):
        metadata_bits.append(carrier_data[i] & 0x01)

    metadata_bytes = bytearray()
    for i in range(0, len(metadata_bits), 8):
        byte = 0
        for bit in metadata_bits[i:i+8]:
            byte = (byte << 1) | bit
        metadata_bytes.append(byte)

    data_length = int.from_bytes(metadata_bytes, 'big')
    encrypted_data_bits = []
    for i in range(32, 32 + data_length * 8):
        encrypted_data_bits.append(carrier_data[i] & 0x01)

    encrypted_data = bytearray()
    for i in range(0, len(encrypted_data_bits), 8):
        byte = 0
        for bit in encrypted_data_bits[i:i+8]:
            byte = (byte << 1) | bit
        encrypted_data.append(byte)

    key = base64.b64decode(encrypted_key)
    decrypted_data = sm4_decrypt(bytes(encrypted_data), key)
    hidden_img = Image.open(io.BytesIO(decrypted_data))
    return hidden_img

# Text Steganography Functions
def embed_data_in_image(image_path, data, output_path):
    img = Image.open(image_path)
    img = img.convert('RGB')
    img_data = np.array(img)
    
    flat_img = img_data.flatten()
    data_length = len(data)
    metadata = data_length.to_bytes(4, 'big')
    combined_data = metadata + data
    
    if len(combined_data) * 8 > len(flat_img):
        raise ValueError("Data is too large to fit in the image.")

    for i in range(len(combined_data)):
        byte = combined_data[i]
        for bit_pos in range(8):
            bit = (byte >> (7 - bit_pos)) & 0x01
            flat_img[i * 8 + bit_pos] = (flat_img[i * 8 + bit_pos] & 0xFE) | bit
    
    new_img_data = flat_img.reshape(img_data.shape)
    new_img = Image.fromarray(new_img_data, 'RGB')
    new_img.save(output_path)

def extract_data_from_image(image_path):
    img = Image.open(image_path)
    img_data = np.array(img).flatten()
    
    metadata_bits = []
    for i in range(32):
        metadata_bits.append(img_data[i] & 0x01)
    
    metadata_bytes = bytearray()
    for i in range(0, len(metadata_bits), 8):
        byte = 0
        for bit in metadata_bits[i:i+8]:
            byte = (byte << 1) | bit
        metadata_bytes.append(byte)
    
    data_length = int.from_bytes(metadata_bytes, 'big')
    
    data_bits = []
    for i in range(32, 32 + data_length * 8):
        data_bits.append(img_data[i] & 0x01)
    
    data = bytearray()
    for i in range(0, len(data_bits), 8):
        byte = 0
        for bit in data_bits[i:i+8]:
            byte = (byte << 1) | bit
        data.append(byte)
    
    return bytes(data)

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        db = get_db()
        user = db.execute(
            'SELECT * FROM users WHERE username = ?', (username,)
        ).fetchone()
        
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        
        db = get_db()
        
        # Check if user exists
        existing_user = db.execute(
            'SELECT id FROM users WHERE username = ?', (username,)
        ).fetchone()
        
        if existing_user:
            flash('Username already exists', 'error')
            return render_template('register.html')
        
        # Insert new user
        db.execute(
            'INSERT INTO users (username, password_hash, email) VALUES (?, ?, ?)',
            (username, generate_password_hash(password), email)
        )
        db.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html')

@app.route('/image_steganography', methods=['GET', 'POST'])
def image_steganography():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        operation = request.form['operation']
        
        if operation == 'embed':
            carrier_file = request.files['carrier_image']
            hidden_file = request.files['hidden_image']
            
            if carrier_file and hidden_file:
                # Generate unique filenames to avoid conflicts
                carrier_filename = f"carrier_{session['user_id']}_{carrier_file.filename}"
                hidden_filename = f"hidden_{session['user_id']}_{hidden_file.filename}"
                output_filename = f"output_{session['user_id']}_image.png"
                
                carrier_path = os.path.join(app.config['UPLOAD_FOLDER'], carrier_filename)
                hidden_path = os.path.join(app.config['UPLOAD_FOLDER'], hidden_filename)
                output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
                
                carrier_file.save(carrier_path)
                hidden_file.save(hidden_path)
                
                key = get_random_bytes(16)
                encrypted_key = base64.b64encode(key).decode()
                
                try:
                    embed_image_in_image(carrier_path, hidden_path, output_path, encrypted_key)
                    
                    # Log the operation in database
                    db = get_db()
                    db.execute(
                        'INSERT INTO operations (user_id, operation_type, filename) VALUES (?, ?, ?)',
                        (session['user_id'], 'image_embed', output_filename)
                    )
                    db.commit()
                    
                    return jsonify({
                        'success': True,
                        'message': 'Image embedded successfully!',
                        'key': encrypted_key,
                        'output_image': output_filename
                    })
                except Exception as e:
                    return jsonify({'success': False, 'message': str(e)})
        
        elif operation == 'extract':
            encrypted_file = request.files['encrypted_image']
            key = request.form['key']
            
            if encrypted_file:
                encrypted_filename = f"encrypted_{session['user_id']}_{encrypted_file.filename}"
                output_filename = f"extracted_{session['user_id']}_image.png"
                
                encrypted_path = os.path.join(app.config['UPLOAD_FOLDER'], encrypted_filename)
                output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
                
                encrypted_file.save(encrypted_path)
                
                try:
                    extracted_img = extract_image_from_image(encrypted_path, key)
                    extracted_img.save(output_path)
                    
                    # Log the operation in database
                    db = get_db()
                    db.execute(
                        'INSERT INTO operations (user_id, operation_type, filename) VALUES (?, ?, ?)',
                        (session['user_id'], 'image_extract', output_filename)
                    )
                    db.commit()
                    
                    return jsonify({
                        'success': True,
                        'message': 'Image extracted successfully!',
                        'extracted_image': output_filename
                    })
                except Exception as e:
                    return jsonify({'success': False, 'message': str(e)})
    
    return render_template('image_stego.html')

@app.route('/text_steganography', methods=['GET', 'POST'])
def text_steganography():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        operation = request.form['operation']
        
        if operation == 'embed':
            carrier_file = request.files['carrier_image']
            text = request.form['text']
            
            if carrier_file and text:
                carrier_filename = f"text_carrier_{session['user_id']}_{carrier_file.filename}"
                output_filename = f"text_output_{session['user_id']}_image.png"
                
                carrier_path = os.path.join(app.config['UPLOAD_FOLDER'], carrier_filename)
                output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
                
                carrier_file.save(carrier_path)
                
                key = get_random_bytes(16)
                encrypted_key = base64.b64encode(key).decode()
                
                try:
                    encrypted_text = sm4_encrypt(text.encode(), key)
                    embed_data_in_image(carrier_path, encrypted_text, output_path)
                    
                    # Log the operation in database
                    db = get_db()
                    db.execute(
                        'INSERT INTO operations (user_id, operation_type, filename) VALUES (?, ?, ?)',
                        (session['user_id'], 'text_embed', output_filename)
                    )
                    db.commit()
                    
                    return jsonify({
                        'success': True,
                        'message': 'Text embedded successfully!',
                        'key': encrypted_key,
                        'output_image': output_filename
                    })
                except Exception as e:
                    return jsonify({'success': False, 'message': str(e)})
        
        elif operation == 'extract':
            encrypted_file = request.files['encrypted_image']
            key = request.form['key']
            
            if encrypted_file:
                encrypted_filename = f"text_encrypted_{session['user_id']}_{encrypted_file.filename}"
                encrypted_path = os.path.join(app.config['UPLOAD_FOLDER'], encrypted_filename)
                encrypted_file.save(encrypted_path)
                
                try:
                    extracted_data = extract_data_from_image(encrypted_path)
                    decrypted_text = sm4_decrypt(extracted_data, base64.b64decode(key)).decode()
                    
                    # Log the operation in database
                    db = get_db()
                    db.execute(
                        'INSERT INTO operations (user_id, operation_type) VALUES (?, ?)',
                        (session['user_id'], 'text_extract')
                    )
                    db.commit()
                    
                    return jsonify({
                        'success': True,
                        'message': 'Text extracted successfully!',
                        'text': decrypted_text
                    })
                except Exception as e:
                    return jsonify({'success': False, 'message': str(e)})
    
    return render_template('text_stego.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)