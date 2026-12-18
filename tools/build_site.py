# Builds the public GitHub Pages copy of the invited-lecturer dashboard.
# Usage: python3 build_site.py [<database.xlsx> <HK262 draft.xlsx> <output folder>]
# With no arguments it builds from the project's master files into github-pages/site/.
# The output folder gets index.html + data.js. Emails, phone numbers, birth dates and CV links are removed.
import json, os, re, subprocess, sys, tempfile, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
DASH = HERE if os.path.exists(os.path.join(HERE, 'build_data.py')) else os.path.join(HERE, '..', 'dashboard')
P = '/mnt/project-files/'
db, hk, out = (sys.argv[1:4] if len(sys.argv) > 3 else
    [P + 'Database/Invited_Lecturers_Database.xlsx', P + 'OISP HK262/HK262_KTHH_Du thao DS mon moi giang GVNN.xlsx', os.path.join(HERE, 'site')])
os.makedirs(out, exist_ok=True)
tmp = tempfile.mkdtemp()
subprocess.run([sys.executable, '-I', os.path.join(DASH, 'build_data.py'), db, hk, tmp], check=True)

EMAIL = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')
PHONE = re.compile(r'(?<![\w/=])\+?\(?\d[\d ().-]{7,}\d(?![\w/])')
DATE = re.compile(r'\b\d{1,2}/\d{1,2}/(19[3-9]\d|200\d)\b')  # dates before 2010 = likely birth dates
DROP = {'cv', 'email', 'sdt', 'phone', 'ngay_sinh', 'dob'}
def scrub(v):
    if isinstance(v, str):
        v = EMAIL.sub('[đã ẩn]', v); v = PHONE.sub('[đã ẩn]', v); v = DATE.sub('[đã ẩn]', v)
    return v
data = {}
for f in sorted(os.listdir(tmp)):
    rows = json.load(open(os.path.join(tmp, f)))['rows']
    data[f[:-5]] = [{k: ('' if k in DROP else scrub(v)) for k, v in r.items()} for r in rows]
stamp = datetime.datetime.now().strftime('%d/%m/%Y %H:%M')
with open(os.path.join(out, 'data.js'), 'w') as fh:
    fh.write('window.GV_DATA = ' + json.dumps(data, ensure_ascii=False) + ';\nwindow.GV_BUILT = ' + json.dumps(stamp) + ';\n')

body = open(os.path.join(DASH, 'index.html')).read()
body = re.sub(r'<meta name="dash-[^>]*>\s*', '', body)
# No CV links on the public site (CVs carry emails, phones, birth dates).
body = body.replace('<th data-field="cv">CV</th>', '')
body = re.sub(r"const cv = c\(tr, ''\);\s*\n\s*if \(/\^https\?.*?\n", '\n', body)
body = body.replace('Email, số điện thoại và ngày sinh không đưa lên trang này',
                    'Email, số điện thoại, ngày sinh và CV không đưa lên trang công khai này')
body = body.replace('<li>Nhờ Claude làm mới trang; số liệu và danh sách trên trang sẽ đổi theo file.</li>',
                    '<li>Nhờ Claude làm mới trang; số liệu và danh sách trên trang sẽ đổi theo file.</li><li>Cập nhật lần cuối: <span id="built"></span>.</li>')
head = open(os.path.join(HERE, 'shell_head.html')).read()
open(os.path.join(out, 'index.html'), 'w').write(head + body + '\n<script>document.getElementById("built").textContent = window.GV_BUILT;</script>\n</body>\n</html>\n')
# Final check: nothing that looks like an email may remain.
left = EMAIL.findall(open(os.path.join(out, 'data.js')).read())
assert not left, left
import shutil; shutil.copy(os.path.join(HERE, 'd3.min.js'), out)
print('Built', out, {k: len(v) for k, v in data.items()})
