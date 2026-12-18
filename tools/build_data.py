# Builds the dashboard's JSON data files from the faculty workbook and the HK262 draft.
import openpyxl, json, datetime, sys, os
DB = sys.argv[1]; HK = sys.argv[2]; OUT = sys.argv[3]
def val(c):
    if isinstance(c,(datetime.datetime,datetime.date)): return c.strftime('%d/%m/%Y')
    if isinstance(c,str):
        c=c.strip(); return c or None
    return c
def rows(ws, start):
    for r in ws.iter_rows(min_row=start):
        yield [val(c.value) for c in r], r
def save(name, data, meta):
    json.dump({"rows":data,"meta":meta}, open(os.path.join(OUT,name),'w'), ensure_ascii=False, indent=0)
src = [{"label":"Workbook","value":"Database/Invited_Lecturers_Database.xlsx"}]
wb = openpyxl.load_workbook(DB, data_only=True)

# Topics
huong=[]
for v,_ in rows(wb['Tổng quan nhóm'], 5):
    if v[0] in ('CE','BT','FT') and v[1] and v[2]:
        huong.append({"nhom":v[0],"ma_huong":v[1],"huong":v[2]})
    elif v[0]=='Theo nhóm': break
save('huong.json', huong, src+[{"label":"Sheet","value":"Tổng quan nhóm"}])

# Courses
mon=[]
for v,_ in rows(wb['Nhóm – Hướng – Môn'], 2):
    if not v[1] or not v[4]: continue
    mon.append({"nhom":v[0],"ma_huong":v[1],"ma_mh":v[3] or "(chưa có mã)","ten_mh":v[4],"hk_oisp":v[5] or "—","nguon":v[6]})
save('mon.json', mon, src+[{"label":"Sheet","value":"Nhóm – Hướng – Môn"}])

# Lecturers
ws = wb['CSDL GVTG']; gv=[]
for v,r in rows(ws, 2):
    if not v[2]: continue
    link = r[6].hyperlink.target if r[6].hyperlink else None
    if v[1]: trang_thai = 'Có MSTG'
    else: trang_thai = v[4] or 'Chưa có MSTG'
    gv.append({"stt":v[0],"mstg":str(v[1]) if v[1] else "","ho_ten":v[2],
      "loai":v[30] or "GVNN","trang_thai":trang_thai,
      "gstg":v[31] or "","gstg_den":v[32] or "",
      "co_quan":v[22] or "","mon_du_kien":" – ".join(x for x in [v[24],v[25]] if x) or "",
      "nhan_xet":v[5] or "","cv":link or "","ghi_chu":v[36] or "","cap_nhat":v[35] or ""})
save('gvtg.json', gv, src+[{"label":"Sheet","value":"CSDL GVTG (không gồm email, SĐT, ngày sinh)"}])

# Links lecturer-topic
lk=[]
for v,_ in rows(wb['Liên kết GVTG – Hướng'], 2):
    if not v[0] or not v[3]: continue
    lk.append({"ho_ten":v[0],"ma_huong":v[3],"nhom":v[3][:2],"mon":v[5] or "","can_cu":v[6] or "","muc_do":v[7] or ""})
save('lienket.json', lk, src+[{"label":"Sheet","value":"Liên kết GVTG – Hướng"}])

# History
ls=[]
for v,_ in rows(wb['Lịch sử mời giảng'], 2):
    if not v[0] or not v[1]: continue
    ls.append({"hoc_ky":v[0],"ma_mh":v[1],"ten_mh":v[2],"nganh":v[5] or "","khoa":str(v[7] or ""),"so_tiet":v[9],
      "bat_dau":v[13] or "","ket_thuc":v[14] or "","mstg":str(v[18] or ""),"ho_ten":v[19],"da_day":v[26] or "Chưa xác nhận","ghi_chu":v[25] or ""})
save('lichsu.json', ls, src+[{"label":"Sheet","value":"Lịch sử mời giảng"}])

# KPI targets
kpi=[]
for v,_ in rows(wb['KPI'], 4):
    if isinstance(v[0],int) and 2020<v[0]<2040:
        kpi.append({"nam":v[0],"luot_chi_tieu":v[1],"mon_chi_tieu":v[4]})
save('kpi.json', kpi, src+[{"label":"Sheet","value":"KPI (chỉ tiêu OISP, KHCL 2026–2030)"}])

# HK262 draft
hsrc=[{"label":"Workbook","value":"OISP HK262/HK262_KTHH_Du thao DS mon moi giang GVNN.xlsx"}]
hw = openpyxl.load_workbook(HK, data_only=True)
dx=[]
for v,_ in rows(hw['1. BM MON MG GVNN'], 1):
    if isinstance(v[0],int) and v[0]>=1 and v[2]:
        ms = v[18] or ""
        dx.append({"stt":v[0],"ma_mh":v[1] if v[1] and not v[1].startswith('[') else "(Khoa bổ sung)","ten_mh":v[2],
          "nganh":v[5],"khoa":str(v[7]) if v[7] and not str(v[7]).startswith('[') else "(Khoa bổ sung)",
          "so_tiet":v[9],"bat_dau":v[13] if v[13] and not v[13].startswith('[') else "",
          "ket_thuc":v[14] if v[14] and not v[14].startswith('[') else "",
          "mstg":ms if ms!='CSDL lần đầu' else "","ho_ten":v[19],
          "tinh_trang":"Mời lại / có MSTG" if ms and ms!='CSDL lần đầu' else "Ứng viên – chưa có MSTG",
          "ghi_chu":v[25] or ""})
save('hk262.json', dx, hsrc+[{"label":"Sheet","value":"1. BM MON MG GVNN (bản nháp, chưa gửi OISP)"}])
dk=[]
for v,_ in rows(hw['4. Đối chiếu KPI (nháp)'], 5):
    if v[0] and isinstance(v[3],int):
        dk.append({"nganh":v[0],"khoa":str(v[1]),"mon_co":v[2],"so_mon":v[3],"ung_vien":v[4],"so_mon_neu_kip":v[5],"thieu":v[6],"goi_y":v[7] or ""})
save('hk262_kpi.json', dk, hsrc+[{"label":"Sheet","value":"4. Đối chiếu KPI (nháp)"}])
bs=[]
for v,_ in rows(hw['5. Khoa cần bổ sung'], 3):
    if isinstance(v[0],int): bs.append({"so":v[0],"noi_dung":v[1],"ap_dung":v[3] or "","ghi_chu":v[4] or ""})
save('hk262_bosung.json', bs, hsrc+[{"label":"Sheet","value":"5. Khoa cần bổ sung"}])
for f in sorted(os.listdir(OUT)): print(f, len(json.load(open(os.path.join(OUT,f)))['rows']))
