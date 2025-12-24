from flask import Flask, render_template, request, redirect, url_for
import pymysql
import os
SENDGRID_API_KEY = os.environ.get("SENDGRID_API_KEY")


app = Flask(__name__)

def get_db():
    return pymysql.connect(
        host='localhost',
        user='root',
        password='',
        database='sekolah',
        cursorclass=pymysql.cursors.DictCursor
    )

@app.route("/")
def dashboard():
    conn = get_db()
    cursor = conn.cursor()

    # ambil semua mapel
    cursor.execute("""
        SELECT id_pelajaran, nama_pelajaran
        FROM pelajaran
        ORDER BY id_pelajaran ASC
    """)
    mapel = cursor.fetchall()

    # ambil id_pelajaran dari URL (?id_pelajaran=4)
    id_pelajaran_aktif = request.args.get("id_pelajaran", type=int)

    # jika belum klik mapel → pakai mapel pertama
    if not id_pelajaran_aktif and mapel:
        id_pelajaran_aktif = mapel[0]['id_pelajaran']

    # ambil nilai SESUAI mapel
    cursor.execute("""
        SELECT 
            s.nisn,
            s.nama,
            n.id_pelajaran,
            n.tugas1, n.tugas2, n.tugas3,
            n.quis1, n.tugas4, n.tugas5, n.tugas6,
            n.quis2, n.uts, n.uas
        FROM nilai n
        JOIN siswa s ON n.nisn = s.nisn
        WHERE n.id_pelajaran = %s
    """, (id_pelajaran_aktif,))
    data = cursor.fetchall()

    conn.close()

    return render_template(
        "dashboard.html",
        data=data,
        mapel=mapel,
        id_pelajaran_aktif=id_pelajaran_aktif
    )


@app.route("/recap")
def recap():
    db = get_db()
    cursor = db.cursor()

    id_pelajaran = request.args.get('id_pelajaran', type=int)

    # semua mapel
    cursor.execute("""
        SELECT id_pelajaran, nama_pelajaran
        FROM pelajaran
        ORDER BY id_pelajaran
    """)
    mapel = cursor.fetchall()

    # semua siswa (INI PENTING)
    cursor.execute("""
        SELECT nisn, nama
        FROM siswa
        ORDER BY nama
    """)
    siswa_all = cursor.fetchall()

    data = []
    if id_pelajaran:
        cursor.execute("""
            SELECT 
                s.nisn,
                s.nama,
                n.tugas1, n.tugas2, n.tugas3,
                n.quis1, n.tugas4, n.tugas5, n.tugas6,
                n.quis2, n.uts, n.uas
            FROM siswa s
            LEFT JOIN nilai n 
                ON s.nisn = n.nisn 
               AND n.id_pelajaran = %s
        """, (id_pelajaran,))
        data = cursor.fetchall()

    db.close()

    return render_template(
        "recap.html",
        mapel=mapel,
        data=data,
        siswa_all=siswa_all,
        id_pelajaran_aktif=id_pelajaran
    )

@app.route('/tambah_mapel', methods=['GET', 'POST'])
def tambah_mapel():
    if request.method == 'POST':
        nama_pelajaran = request.form['mapel']
        kkm = request.form['kkm']

        conn = get_db()
        cursor = conn.cursor()

        sql = """
            INSERT INTO pelajaran (nama_pelajaran, kkm)
            VALUES (%s, %s)
        """
        cursor.execute(sql, (nama_pelajaran, kkm))
        conn.commit()

        cursor.close()
        conn.close()

        return redirect(url_for('dashboard'))

    return render_template('tambah_mapel.html')


@app.route("/input_nilai/<kolom>", methods=["POST"])
def input_nilai(kolom):
    kolom_valid = [
        "tugas1", "tugas2", "tugas3",
        "quis1", "tugas4", "tugas5", "tugas6",
        "quis2", "uts", "uas"
    ]

    if kolom not in kolom_valid:
        return "Kolom tidak valid", 400

    db = get_db()
    cursor = db.cursor()

    id_pelajaran = request.form.get("id_pelajaran", type=int)

    # ambil semua siswa
    cursor.execute("SELECT nisn FROM siswa")
    siswa = cursor.fetchall()

    for s in siswa:
        nisn = s["nisn"]
        nilai = request.form.get(f"nilai_{nisn}")

        # ⬇️ FIX UTAMA (0 tetap masuk, kosong di-skip)
        if nilai is not None and nilai != "":
            cursor.execute("""
                SELECT id_nilai
                FROM nilai
                WHERE nisn=%s AND id_pelajaran=%s
            """, (nisn, id_pelajaran))

            ada = cursor.fetchone()

            if ada:
                cursor.execute(
                    f"UPDATE nilai SET {kolom}=%s WHERE nisn=%s AND id_pelajaran=%s",
                    (nilai, nisn, id_pelajaran)
                )
            else:
                cursor.execute(
                    f"INSERT INTO nilai (nisn, id_pelajaran, {kolom}) VALUES (%s, %s, %s)",
                    (nisn, id_pelajaran, nilai)
                )

    db.commit()
    db.close()

    return redirect(url_for("recap", id_pelajaran=id_pelajaran))

@app.route("/kehadiran")
def kehadiran():
    db = get_db()
    cursor = db.cursor()

    cursor.execute("SELECT nisn, nama FROM siswa")
    siswa = cursor.fetchall()

    cursor.execute("""
        SELECT DISTINCT tanggal FROM absensi
        ORDER BY tanggal
    """)
    tanggal = [r["tanggal"].strftime("%d-%m-%Y") for r in cursor.fetchall()]

    data = []
    for s in siswa:
        cursor.execute("""
            SELECT tanggal, status
            FROM absensi
            WHERE nisn=%s
        """, (s["nisn"],))

        kehadiran = {
            r["tanggal"].strftime("%d-%m-%Y"): r["status"]
            for r in cursor.fetchall()
        }

        data.append({
            "nisn": s["nisn"],
            "nama": s["nama"],
            "kehadiran": kehadiran
        })

    db.close()
    return render_template("kehadiran.html",
        siswa=siswa,
        data=data,
        tanggal=tanggal
    )

@app.route("/input_absensi", methods=["POST"])
def input_absensi():
    db = get_db()
    cursor = db.cursor()

    tanggal = request.form["tanggal"]

    cursor.execute("SELECT nisn FROM siswa")
    siswa = cursor.fetchall()

    for s in siswa:
        status = request.form.get(f"hadir_{s['nisn']}")

        cursor.execute("""
            INSERT INTO absensi (nisn, tanggal, status)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE status=%s
        """, (s["nisn"], tanggal, status, status))

    db.commit()
    db.close()
    return redirect(url_for("kehadiran"))

@app.route("/tambah_siswa", methods=["POST"])
def tambah_siswa():
    db = get_db()
    cursor = db.cursor()

    nisn = request.form["nisn"]
    nama = request.form["nama"]

    cursor.execute("""
        INSERT INTO siswa (nisn, nama)
        VALUES (%s, %s)
    """, (nisn, nama))

    db.commit()
    db.close()
    return redirect(url_for("kehadiran"))

@app.route("/rapot")
def rapot():
    db = get_db()
    cursor = db.cursor()

    # =========================
    # NILAI PER MAPEL + KKM
    # =========================
    cursor.execute("""
        SELECT
            s.nisn,
            s.nama,
            p.id_pelajaran,
            p.kkm,

            (
                COALESCE(n.tugas1,0) + COALESCE(n.tugas2,0) + COALESCE(n.tugas3,0) +
                COALESCE(n.quis1,0) +
                COALESCE(n.tugas4,0) + COALESCE(n.tugas5,0) + COALESCE(n.tugas6,0) +
                COALESCE(n.quis2,0) +
                COALESCE(n.uts,0) + COALESCE(n.uas,0)
            ) AS total_nilai,

            (
                (n.tugas1 IS NOT NULL) +
                (n.tugas2 IS NOT NULL) +
                (n.tugas3 IS NOT NULL) +
                (n.quis1 IS NOT NULL) +
                (n.tugas4 IS NOT NULL) +
                (n.tugas5 IS NOT NULL) +
                (n.tugas6 IS NOT NULL) +
                (n.quis2 IS NOT NULL) +
                (n.uts IS NOT NULL) +
                (n.uas IS NOT NULL)
            ) AS jumlah_nilai

        FROM siswa s
        LEFT JOIN nilai n ON s.nisn = n.nisn
        LEFT JOIN pelajaran p ON n.id_pelajaran = p.id_pelajaran
        ORDER BY s.nisn
    """)
    nilai_mapel = cursor.fetchall()

    # =========================
    # ABSENSI
    # =========================
    cursor.execute("""
        SELECT
            nisn,
            SUM(status='Hadir') AS hadir,
            SUM(status='Tidak Hadir') AS tidak_hadir,
            SUM(status='Tanpa Keterangan') AS tanpa_keterangan
        FROM absensi
        GROUP BY nisn
    """)
    absensi = {a["nisn"]: a for a in cursor.fetchall()}

    # =========================
    # PROSES RAPOT
    # =========================
    rapot_data = {}

    for n in nilai_mapel:
        nisn = n["nisn"]

        if nisn not in rapot_data:
            rapot_data[nisn] = {
                "nisn": nisn,
                "nama": n["nama"],
                "total_nilai": 0,
                "total_rata": 0,
                "jumlah_mapel": 0,
                "mapel_tidak_lulus": 0
            }

        if n["id_pelajaran"] is None:
            continue

        total = n["total_nilai"]
        jumlah = n["jumlah_nilai"]
        rata = round(total / jumlah, 2) if jumlah > 0 else 0

        rapot_data[nisn]["total_nilai"] += total
        rapot_data[nisn]["total_rata"] += rata
        rapot_data[nisn]["jumlah_mapel"] += 1

        if rata < n["kkm"]:
            rapot_data[nisn]["mapel_tidak_lulus"] += 1

    hasil = []

    for r in rapot_data.values():
        a = absensi.get(r["nisn"], {
            "hadir": 0,
            "tidak_hadir": 0,
            "tanpa_keterangan": 0
        })

        rata_akhir = round(
            r["total_rata"] / r["jumlah_mapel"], 2
        ) if r["jumlah_mapel"] > 0 else 0

        lulus = (
    r["jumlah_mapel"] > 0 and        # ⬅️ WAJIB ADA NILAI
    r["total_nilai"] > 0 and         # ⬅️ NILAI TIDAK BOLEH 0
    r["mapel_tidak_lulus"] <= 3 and
    a["tanpa_keterangan"] < 20 and
    a["tidak_hadir"] < 20
)


        hasil.append({
            **r,
            "rata_rata": rata_akhir,
            **a,
            "status": "LULUS" if lulus else "TIDAK LULUS"
        })

    # =========================
    # SORTING & RANKING
    # =========================
    hasil.sort(key=lambda x: x["rata_rata"], reverse=True)

    for i, h in enumerate(hasil, start=1):
        h["ranking"] = i

    # =========================
    # SIMPAN KE DATABASE
    # =========================
    cursor.execute("DELETE FROM hasil_rapot")  # reset data lama

    for h in hasil:
        cursor.execute("""
            INSERT INTO hasil_rapot
            (nisn, total_nilai, rata_rata, ranking, mapel_tidak_lulus, status)
            VALUES (%s,%s,%s,%s,%s,%s)
        """, (
            h["nisn"],
            h["total_nilai"],
            h["rata_rata"],
            h["ranking"],
            h["mapel_tidak_lulus"],
            h["status"]
        ))

    db.commit()

    db.close()
    return render_template("rapot.html", rapot=hasil)

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask import redirect, url_for

@app.route("/kirim_email_semua", methods=["POST"])
def kirim_email_semua():
    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
        SELECT
            s.nama,
            s.email_ortu,
            h.total_nilai,
            h.rata_rata,
            h.ranking,
            h.status
        FROM hasil_rapot h
        JOIN siswa s ON h.nisn = s.nisn
        WHERE s.email_ortu IS NOT NULL AND s.email_ortu != ''
    """)
    siswa_list = cursor.fetchall()

    if not siswa_list:
        return "Tidak ada email orang tua", 400

    EMAIL_PENGIRIM = "intanfebiana32@gmail.com"
    APP_PASSWORD = "wgekvforluubnvgz"

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(EMAIL_PENGIRIM, APP_PASSWORD)

        for s in siswa_list:
            msg = MIMEMultipart()
            msg["From"] = EMAIL_PENGIRIM
            msg["To"] = s["email_ortu"]
            msg["Subject"] = "Laporan Hasil Belajar Siswa"

            body = f"""
Yth. Orang Tua/Wali,

Laporan hasil belajar {s['nama']} telah tersedia.

Ringkasan:
- Total Nilai        : {s['total_nilai']}
- Rata-rata nilai    : {s['rata_rata']}
- Status             : {s['status']}

Silakan login ke sistem sekolah untuk melihat rapot lengkap.

Hormat kami,
Admin Sekolah
"""
            msg.attach(MIMEText(body, "plain"))
            server.send_message(msg)

        server.quit()

    except Exception as e:
        return f"Gagal mengirim email: {e}", 500


    db.close()
    return redirect(url_for("rapot"))


if __name__ == "__main__":
    app.run(debug=True)