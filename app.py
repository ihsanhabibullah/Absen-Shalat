from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mysqldb import MySQL
import MySQLdb.cursors
import bcrypt
from datetime import datetime

app = Flask(__name__)
app.secret_key = "supersecretkey"

app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'db_absen_shalat'
app.config['MYSQL_CURSORCLASS'] = 'DictCursor'

mysql = MySQL(app)



@app.route("/")
def index():
    return render_template("index.html")  # tanpa form wali!

#                        LOGIN GURU   ----------------------------------------------------


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form['username']
        password = request.form['password'].encode('utf-8')

        cursor = mysql.connection.cursor()
        cursor.execute("SELECT * FROM guru WHERE username=%s", (username,))
        akun = cursor.fetchone()

        if akun and bcrypt.checkpw(password, akun['password'].encode('utf-8')):
            session['login'] = True
            session['id_guru'] = akun['id_guru']
            session['nama_guru'] = akun['nama']
            return redirect(url_for('absen'))

        flash("Username atau password salah", "danger")
        return redirect(url_for('login'))

    return render_template("login.html")

#                       Membuat Akun ADMIN   ----------------------------------------------------

@app.route('/seeder')
def seeder() :
    
    username="guru"
    password="guru123"
    nama="guru1"

    bytesPassword=password.encode('utf-8')
    hashed=bcrypt.gensalt()
    hashPassword=bcrypt.hashpw(bytesPassword,salt=hashed)

    cursor=mysql.connection.cursor()
    cursor.execute('INSERT IGNORE INTO guru (username,password,nama) VALUES (%s,%s,%s)',[username,hashPassword,nama])
    mysql.connection.commit()
    cursor.close()

    return "Data admin berhasil ditambahkan"

#                          LOGOUT   ----------------------------------------------------


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('index'))

#                      DASHBOARD GURU   ----------------------------------------------------


@app.route("/dashboard")
def dashboard():
    if 'login' not in session:
        return redirect(url_for('login'))
    return render_template("dashboard.html")

#                        CRUD KELAS   ----------------------------------------------------

@app.route("/kelas")
def kelas():
    if 'login' not in session:
        return redirect(url_for('login'))
    
    cursor=mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM kelas")
    data = cursor.fetchall()
    cursor.close
    return render_template("kelas/kelas.html", data=data)


@app.route("/create_kelas", methods=["GET", "POST"])
def create_kelas():
    if 'login' not in session:
        return redirect(url_for('login'))

    if request.method=='POST':
        nama=request.form['kode_kelas']
        cursor=mysql.connection.cursor()
        cursor.execute('INSERT INTO kelas (kode_kelas) VALUES (%s)', (nama,))
        mysql.connection.commit()
        cursor.close()
        return redirect (url_for('kelas'))

    return render_template("kelas/create_kelas.html")


@app.route("/edit_kelas/<int:id>", methods=["GET", "POST"])
def edit_kelas(id):
    if 'login' not in session:
        return redirect(url_for('login'))

    cursor = mysql.connection.cursor()

    if request.method=='POST':
        nama=request.form['kode_kelas']
        cursor=mysql.connection.cursor()
        cursor.execute('UPDATE kelas SET kode_kelas=%s WHERE id_kelas=%s', (nama,id,))
        mysql.connection.commit()
        cursor.close()
        return redirect (url_for('kelas'))

    cnn=mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cnn.execute('SELECT * FROM kelas WHERE id_kelas=%s',(id,))
    kelas=cnn.fetchone()
    cnn.close()
    return render_template('kelas/edit_kelas.html', data=kelas)


@app.route("/hapus_kelas/<int:id>", methods=["GET", "POST"])
def hapus_kelas(id):
    cursor = mysql.connection.cursor()
    cursor.execute("DELETE FROM kelas WHERE id_kelas=%s", (id,))
    mysql.connection.commit()
    cursor.close()
    return redirect(url_for("kelas"))

@app.route('/lihat_murid/<int:id>',methods=['GET','POST'])
def lihat_murid(id):
    cursor=mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('SELECT siswa.id_siswa,siswa.nama_siswa,kelas.kode_kelas FROM siswa JOIN kelas ON siswa.id_kelas=kelas.id_kelas WHERE siswa.id_kelas=%s',[id])
    data_murid=cursor.fetchall()
    cursor.execute('SELECT * FROM kelas WHERE id_kelas=%s',[id])
    data_kelas =cursor.fetchone()
    cursor.close()
    return render_template('kelas/lihat_murid.html',data_murid=data_murid,data_kelas=data_kelas)


#                       CRUD SISWA   ----------------------------------------------------

@app.route("/siswa")
def siswa():
    if 'login' not in session:
        return redirect(url_for('login'))

    cnn=mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cnn.execute("SELECT  siswa.id_siswa , siswa.nama_siswa , kelas.kode_kelas from kelas JOIN siswa ON siswa.id_kelas = kelas.id_kelas") 
    data=cnn.fetchall()
    cnn.close()

    return render_template("siswa/siswa.html", data=data)


@app.route("/create_siswa", methods=["GET", "POST"])
def create_siswa():
    if 'login' not in session:
        return redirect(url_for('login'))

    cursor = mysql.connection.cursor()

    if request.method == "POST":
        nama_siswa = request.form['nama_siswa']
        status = request.form['status']
        id_kelas = request.form['id_kelas']
        cursor.execute("INSERT INTO siswa (nama_siswa, status, id_kelas) VALUES(%s, %s, %s)",(nama_siswa, status, id_kelas))
        mysql.connection.commit()
        return redirect(url_for("siswa"))

    cursor=mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('SELECT * FROM kelas')
    kelas=cursor.fetchall()
    cursor.close()

    return render_template("siswa/create_siswa.html", data=kelas)


@app.route("/edit_siswa/<int:id>", methods=["GET", "POST"])
def edit_siswa(id):
    cursor = mysql.connection.cursor()

    if request.method=='POST':
        nama=request.form['nama']
        id_kelas=request.form['id_kelas']
        cur=mysql.connection.cursor()
        cur.execute("UPDATE siswa SET nama_siswa=%s , id_kelas=%s WHERE id_siswa=%s",(nama,id_kelas,id))
        mysql.connection.commit()
        cur.close()
        return redirect(url_for('siswa'))
    
    cursor=mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM siswa where id_siswa=%s",(id,))
    siswa=cursor.fetchone()
    cursor.execute('SELECT * FROM  kelas')
    kelas=cursor.fetchall()
    cursor.close()
    return render_template('siswa/edit_siswa.html', data=siswa, data_kelas=kelas)


@app.route("/hapus_siswa/<int:id>")
def hapus_siswa(id):
    cursor = mysql.connection.cursor()
    cursor.execute("DELETE FROM murid WHERE id_murid=%s", (id,))
    mysql.connection.commit()
    return redirect(url_for("siswa"))

#                        CRUD ABSEN 

@app.route("/absen")
def absen():
    if 'login' not in session:
        return redirect(url_for('login'))

    cursor = mysql.connection.cursor()
    cursor.execute('SELECT * FROM absen')
    data = cursor.fetchall()
    cursor.close()
    return render_template("absen/absen.html", data=data)


@app.route("/create_absen", methods=["GET", "POST"])
def create_absen():
    if request.method=='POST':
        nama_absen=request.form['nama_absen']
        tanggal_absen=request.form['tanggal']
        id_kelas=request.form['id_kelas']
        cur=mysql.connection.cursor()
        cur.execute("INSERT INTO absen (nama_absen,tanggal_absen,id_kelas,id_guru) values (%s,%s,%s,%s)",(nama_absen,tanggal_absen,id_kelas,session['id_guru'],))
        mysql.connection.commit()
        cur.close()
        return redirect(url_for('absen'))

    cursor=mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('SELECT * FROM kelas')
    kelas=cursor.fetchall()
    cursor.close()
    return render_template('absen/create_absen.html',data=kelas)

@app.route("/edit_absen/<int:id>", methods=["GET", "POST"])
def edit_absen(id):
    if request.method=='POST':
        nama=request.form['nama']
        tanggal=request.form['tanggal']
        id_kelas=request.form['id_kelas']
        cur=mysql.connection.cursor()
        cur.execute("UPDATE absen SET nama_absen=%s ,tanggal_absen=%s , id_kelas=%s WHERE id_absen=%s",(nama,tanggal,id_kelas,id))
        mysql.connection.commit()
        cur.close()
        return redirect(url_for('absen'))
    
    cursor=mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM absen where id_absen=%s",(id,))
    absen=cursor.fetchone() 
    cursor.execute('SELECT * FROM  kelas')
    kelas=cursor.fetchall()
    cursor.close()
    return render_template('absen/edit_absen.html', data=absen, data_kelas=kelas)

@app.route("/hapus_absen/<int:id>")
def hapus_absen(id):
    cursor = mysql.connection.cursor()
    cursor.execute("DELETE FROM absen WHERE id_absen=%s", (id,))
    mysql.connection.commit()
    return redirect(url_for('absen'))

#               LIHAT DATA ABSEN PER KELAS

@app.route("/absen/lihat/<int:id_absen>")
def lihat_absen(id_absen):
    cursor = mysql.connection.cursor()

    cursor.execute("""
        SELECT murid.*, murid.status 
        FROM murid
        JOIN absen ON murid.id_kelas = absen.id_kelas
        WHERE absen.id_absen=%s
    """, (id_absen,))
    data = cursor.fetchall()

    cursor.execute("SELECT * FROM absen WHERE id_absen=%s", (id_absen,))
    info = cursor.fetchone()

    return render_template("absen/lihat_absen.html", murid=data, absen=info)

#                     HALAMAN WALI

@app.route("/wali")
def wali():
    return render_template("wali/wali.html")  # halaman khusus wali (bukan index utama)

@app.route("/wali/cek", methods=["GET", "POST"])
def wali_cek():
    id_murid = request.args.get("id_murid")
    id_absen = request.args.get("id_absen")

    cursor = mysql.connection.cursor()
    cursor.execute("""
        SELECT murid.nama, murid.status, absen.nama as nama_absen, absen.tanggal 
        FROM murid
        JOIN absen ON murid.id_kelas = absen.id_kelas
        WHERE murid.id_murid=%s AND absen.id_absen=%s
    """, (id_murid, id_absen))

    data = cursor.fetchone()

    return render_template("wali/hasil.html", data=data)


# =====================    Menjalankan Aplikasi     ==============================
if __name__ == "__main__":
    app.run(debug=True)
