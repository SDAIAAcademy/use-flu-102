"""The standalone pages of the Rawnaq file pack: the public charts sheet, two dashboards and the monthly bulletin."""
from __future__ import annotations

import json
from html import escape

CSS = """
*{box-sizing:border-box}body{margin:0;font-family:'Noto Sans Arabic','Segoe UI',Tahoma,Arial,sans-serif;background:#f4f6f9;color:#14213d;line-height:1.7}
header{background:#14213d;color:#fff;padding:18px 22px}header h1{margin:0;font-size:1.35rem}header p{margin:4px 0 0;color:#c9d2e3;font-size:.92rem}
main{max-width:1080px;margin:0 auto;padding:18px}
.banner{background:#fff6d6;border:1px solid #e6cf7a;border-radius:8px;padding:8px 14px;font-size:.9rem;margin-bottom:14px}
.card{background:#fff;border:1px solid #d7dce4;border-radius:10px;padding:16px;margin-bottom:16px}
.card h2{margin:0 0 8px;font-size:1.1rem}.card img{max-width:100%;height:auto;border:1px solid #e3e7ee;border-radius:6px}
dl{display:grid;grid-template-columns:minmax(120px,auto) 1fr;gap:4px 14px;margin:10px 0 0;font-size:.93rem}dt{color:#5b6577}dd{margin:0;min-width:0;overflow-wrap:anywhere}
.filters{display:flex;flex-wrap:wrap;gap:12px;margin-bottom:14px}.filters label{font-size:.85rem;color:#5b6577;display:flex;flex-direction:column;gap:4px}
select{font:inherit;padding:6px 10px;border:1px solid #b9c1ce;border-radius:6px;background:#fff;min-width:170px}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-bottom:16px}
.tile{background:#fff;border:1px solid #d7dce4;border-radius:10px;padding:14px}.tile .v{font-size:2rem;font-weight:700;color:#0f8f7f}
.tile .l{font-size:.9rem}.tile .u{font-size:.8rem;color:#5b6577}
.row{display:grid;grid-template-columns:110px 1fr 70px;gap:8px;align-items:center;margin:5px 0;font-size:.9rem}
.bar{height:16px;background:#0f8f7f;border-radius:3px}.val{text-align:left;direction:ltr}
.state{font-size:.88rem;background:#eef2f7;border-radius:6px;padding:6px 12px;margin-bottom:12px}
details{background:#fff;border:1px solid #d7dce4;border-radius:10px;padding:10px 16px;margin-bottom:14px}summary{cursor:pointer;font-weight:700}
footer{font-size:.82rem;color:#5b6577;padding:8px 22px 28px;max-width:1080px;margin:0 auto}
.ai{border:2px dashed #6b4fa0;background:#f6f2fc}.tag{display:inline-block;background:#6b4fa0;color:#fff;border-radius:999px;padding:1px 12px;font-size:.8rem}
.s{margin:6px 0}.s b{color:#5b6577;font-weight:400;font-size:.85rem;margin-inline-end:6px}
"""


def shell(title: str, sub: str, body: str, script: str = "") -> str:
    return (f'<!doctype html>\n<html lang="ar" dir="rtl">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<title>{escape(title)}</title>\n<style>{CSS}</style>\n</head>\n<body>\n<header><h1>{escape(title)}</h1><p>{escape(sub)}</p></header>\n<main>\n'
            f'<div class="banner">ملف تدريبي لأكاديمية سدايا. شركة رونق جهة افتراضية، وكل أرقامها اصطناعية.</div>\n{body}\n</main>\n{script}</body>\n</html>\n')


def public_page(public, pub) -> str:
    parts = []
    for i, (key, fname, title, sub, *_rest, ans) in enumerate(public):
        s = pub["series"][key]
        head = "مثال محلول" if i == 0 else f"الرسم {i}"
        parts.append(
            f'<section class="card"><h2>{head}: {escape(title)}</h2>\n<img src="charts/{fname}.svg" alt="{escape(title)}، {escape(sub)}">\n'
            f'<dl><dt>كما يرد في صفحة الناشر</dt><dd lang="en" dir="ltr">{escape(s["name"])}</dd>'
            f'<dt>الناشر</dt><dd>{escape(ans[1])}</dd><dt>مصدر البيانات</dt><dd>{escape(ans[0])}</dd>'
            f'<dt>ملاحظة التعريف</dt><dd>{escape(ans[4])}</dd><dt>آخر تحديث</dt><dd>{escape(ans[2])}</dd>'
            f'<dt>الترخيص</dt><dd>CC BY 4.0</dd><dt>الصفحة</dt><dd><a href="{escape(s["page"])}" dir="ltr">{escape(s["page"])}</a></dd></dl></section>')
    body = ('<p>سبعة رسوم من بيانات عامة حقيقية عن المملكة العربية السعودية، جُلبت في 17 نوفمبر 2026 ورُسمت لأغراض التدريب. '
            'تحت كل رسم ما تقوله صفحة الناشر عن بياناته. اقرأ الرسم والملاحظات معًا قبل أن تملأ البطاقة.</p>\n' + "\n".join(parts))
    return shell("رسوم من الإحصاءات العامة", "المختبر 1.1 · بطاقات القراءة", body).replace(
        "شركة رونق جهة افتراضية، وكل أرقامها اصطناعية.", "بيانات هذه الصفحة عامة وحقيقية، من البنك الدولي ومن Our World in Data.")


def dashboard_a(w) -> str:
    rows = [r for r in w["rows"] if r["period"] >= "2025-09"]
    data = [[r["label"], r["district"], r["households"], r["res_t"], r["com_t"], r["rec_t"], r["scheduled"], r["missed"], r["complaints"]] for r in rows]
    months = []
    for r in rows:
        if r["label"] not in months:
            months.append(r["label"])
    districts = [d[0] for d in __import__("world").DISTRICTS]
    body = f"""
<div class="filters">
  <label>الشهر<select id="m">{''.join(f'<option{" selected" if m == months[-1] else ""}>{m}</option>' for m in months)}</select></label>
  <label>الحي<select id="d"><option value="">كل الأحياء</option>{''.join(f'<option>{d}</option>' for d in districts)}</select></label>
  <label>نوع العميل<select id="c"><option value="res" selected>سكني فقط</option><option value="all">سكني وتجاري</option></select></label>
  <label>المؤشر في الرسم<select id="k"><option value="t">الكمية المجموعة</option><option value="r">معدل إعادة التدوير</option><option value="b">البلاغات لكل 1,000 أسرة</option></select></label>
</div>
<div class="state" id="state"></div>
<div class="tiles">
  <div class="tile"><div class="v" id="t1"></div><div class="l">الكمية المجموعة</div><div class="u">ألف طن</div></div>
  <div class="tile"><div class="v" id="t2"></div><div class="l">معدل إعادة التدوير</div><div class="u">% من النفايات المنزلية</div></div>
  <div class="tile"><div class="v" id="t3"></div><div class="l">الجولات الفائتة</div><div class="u">لكل 1,000 جولة مجدولة</div></div>
  <div class="tile"><div class="v" id="t4"></div><div class="l">البلاغات</div><div class="u">لكل 1,000 أسرة</div></div>
</div>
<section class="card"><h2 id="ct"></h2><div id="chart"></div></section>
<details><summary>عن هذه اللوحة: المالك والمصدر والتعريفات</summary>
<dl><dt>المالك</dt><dd>إدارة الأداء والتقارير في رونق. إعداد: محلل البيانات.</dd>
<dt>المصدر</dt><dd>نظام موازين الشاحنات (الكميات)، ونظام البلاغات (البلاغات)، وجدول الجولات (المجدولة والفائتة).</dd>
<dt>التحديث</dt><dd>شهريًا في اليوم الخامس. آخر تحديث: 5 أكتوبر 2026، والبيانات حتى 30 سبتمبر 2026.</dd>
<dt>الكمية المجموعة</dt><dd>بالألف طن. الوضع الافتراضي «سكني فقط»: النفايات المنزلية دون التجارية.</dd>
<dt>معدل إعادة التدوير</dt><dd>المواد المفروزة لإعادة التدوير ÷ النفايات المنزلية المجموعة. لا يشمل النفايات التجارية مهما كان المرشّح.</dd>
<dt>عدد الأسر</dt><dd>تعداد الشركة في يناير 2026، وهو ثابت في كل الأشهر.</dd>
<dt>المرشّحات</dt><dd>تغيّر ما تعرضه اللوحة على شاشتك أنت، ولا تغيّر البيانات ولا ما يراه غيرك.</dd></dl></details>
"""
    script = """<script>
const D=__DATA__;const $=id=>document.getElementById(id);const f=(v,d)=>v.toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});
function agg(rows,all){const s={hh:0,res:0,com:0,rec:0,sch:0,mis:0,cmp:0};for(const r of rows){s.hh+=r[2];s.res+=r[3];s.com+=r[4];s.rec+=r[5];s.sch+=r[6];s.mis+=r[7];s.cmp+=r[8];}
 return {t:(s.res+(all?s.com:0))/1000,r:s.rec/s.res*100,m:s.mis/s.sch*1000,b:s.cmp/s.hh*1000};}
function draw(){const m=$('m').value,d=$('d').value,all=$('c').value==='all',k=$('k').value;
 const month=D.filter(r=>r[0]===m);const rows=d?month.filter(r=>r[1]===d):month;const a=agg(rows,all);
 $('t1').textContent=f(a.t,1);$('t2').textContent=f(a.r,1)+'%';$('t3').textContent=f(a.m,2);$('t4').textContent=f(a.b,1);
 $('state').textContent='المرشّحات المفعّلة: '+m+' · '+(d||'كل الأحياء')+' · '+(all?'سكني وتجاري':'سكني فقط');
 const names={t:'الكمية المجموعة (ألف طن) بحسب الحي',r:'معدل إعادة التدوير (%) بحسب الحي',b:'البلاغات لكل 1,000 أسرة بحسب الحي'};$('ct').textContent=names[k]+' · '+m;
 const per=month.map(r=>[r[1],agg([r],all)[k]]);const mx=Math.max(...per.map(p=>p[1]));const box=$('chart');box.textContent='';
 for(const [n,v] of per){const row=document.createElement('div');row.className='row';const a1=document.createElement('span');a1.textContent=n;
  const b=document.createElement('div');const bar=document.createElement('div');bar.className='bar';bar.style.width=(v/mx*100)+'%';b.appendChild(bar);
  const c=document.createElement('span');c.className='val';c.textContent=f(v,k==='t'?2:1);row.append(a1,b,c);box.appendChild(row);}}
for(const id of ['m','d','c','k'])$(id).addEventListener('change',draw);draw();
</script>
""".replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    return shell("اللوحة أ: الأداء الشهري للجمع وإعادة التدوير", "شركة رونق لإدارة النفايات وإعادة التدوير · مدينة المرفأ", body, script)


def dashboard_b(w) -> str:
    data = [[r["quarter"], r["district"], r["households"], r["closed"], r["open"], r["closed_days"], r["open_days"]] for r in w["dashb"]]
    quarters = []
    for r in w["dashb"]:
        if r["quarter"] not in quarters:
            quarters.append(r["quarter"])
    districts = [d[0] for d in __import__("world").DISTRICTS]
    sv = w["ref"]["survey"]["2026"]
    body = f"""
<div class="filters">
  <label>الفترة<select id="q">{''.join(f'<option{" selected" if q == quarters[-1] else ""}>{q}</option>' for q in quarters)}</select></label>
  <label>الحي<select id="d"><option value="">كل الأحياء</option>{''.join(f'<option>{d}</option>' for d in districts)}</select></label>
  <label>حالة البلاغ<select id="s"><option value="closed" selected>المغلقة فقط</option><option value="all">كل البلاغات</option></select></label>
</div>
<div class="state" id="state"></div>
<div class="tiles">
  <div class="tile"><div class="v" id="t1"></div><div class="l">عدد البلاغات</div><div class="u">بلاغ</div></div>
  <div class="tile"><div class="v" id="t2"></div><div class="l">البلاغات</div><div class="u">لكل 1,000 أسرة</div></div>
  <div class="tile"><div class="v" id="t3"></div><div class="l">متوسط أيام الإغلاق</div><div class="u">يوم</div></div>
  <div class="tile"><div class="v">{sv['pct']}%</div><div class="l">رضا السكان</div><div class="u">استطلاع يونيو 2026 · ±{round(sv['moe'])} نقاط</div></div>
</div>
<section class="card"><h2 id="ct"></h2><div id="chart"></div></section>
<details><summary>عن هذه اللوحة: المالك والمصدر والتعريفات</summary>
<dl><dt>المالك</dt><dd>إدارة الأداء والتقارير في رونق. الاستطلاع تملكه مسؤولة مشاركة الأسر.</dd>
<dt>المصدر</dt><dd>نظام البلاغات؛ والاستطلاع السنوي للسكان.</dd>
<dt>التحديث</dt><dd>البلاغات: شهريًا في اليوم الخامس، وآخر تحديث 5 أكتوبر 2026 ببيانات حتى 30 سبتمبر 2026. الاستطلاع: مرة في السنة، وآخره يونيو 2026.</dd>
<dt>متوسط أيام الإغلاق</dt><dd>مع «المغلقة فقط»: من فتح البلاغ إلى إغلاقه، للبلاغات المغلقة. مع «كل البلاغات»: يُحسب للبلاغ المفتوح عمره حتى نهاية الفترة.</dd>
<dt>رضا السكان</dt><dd>نسبة من أجابوا «راضٍ» أو «راضٍ جدًا» من {sv['n']:,} مجيبًا. هامش الخطأ ±{round(sv['moe'])} نقاط. البلاطة لا تتأثر بأي مرشّح.</dd>
<dt>المرشّحات</dt><dd>تغيّر ما تعرضه اللوحة على شاشتك أنت، ولا تغيّر البيانات ولا ما يراه غيرك.</dd></dl></details>
"""
    script = """<script>
const D=__DATA__;const $=id=>document.getElementById(id);const f=(v,d)=>v.toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});
function agg(rows,all){let hh=0,n=0,days=0;for(const r of rows){hh+=r[2];n+=r[3]+(all?r[4]:0);days+=r[5]+(all?r[6]:0);}return {n:n,b:n/hh*1000,a:days/n};}
function draw(){const q=$('q').value,d=$('d').value,all=$('s').value==='all';const qr=D.filter(r=>r[0]===q);const rows=d?qr.filter(r=>r[1]===d):qr;const a=agg(rows,all);
 $('t1').textContent=f(a.n,0);$('t2').textContent=f(a.b,1);$('t3').textContent=f(a.a,1);
 $('state').textContent='المرشّحات المفعّلة: '+q+' · '+(d||'كل الأحياء')+' · '+(all?'كل البلاغات':'المغلقة فقط');
 $('ct').textContent='البلاغات لكل 1,000 أسرة بحسب الحي · '+q;const per=qr.map(r=>[r[1],agg([r],all).b]);const mx=Math.max(...per.map(p=>p[1]));const box=$('chart');box.textContent='';
 for(const [n,v] of per){const row=document.createElement('div');row.className='row';const a1=document.createElement('span');a1.textContent=n;
  const b=document.createElement('div');const bar=document.createElement('div');bar.className='bar';bar.style.width=(v/mx*100)+'%';b.appendChild(bar);
  const c=document.createElement('span');c.className='val';c.textContent=f(v,1);row.append(a1,b,c);box.appendChild(row);}}
for(const id of ['q','d','s'])$(id).addEventListener('change',draw);draw();
</script>
""".replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    return shell("اللوحة ب: البلاغات ورضا السكان", "شركة رونق لإدارة النفايات وإعادة التدوير · مدينة المرفأ", body, script)


def bulletin(st) -> str:
    def line(i):
        return f'<p class="s"><b>[{i}]</b>{escape(st[i - 1][1])}</p>'
    body = f"""
<section class="card"><h2>كلمة العدد · مسؤولة الاتصال</h2>
{line(1)}
<p class="s">في هذا العدد ملخص لوحة الأداء الشهرية، وكلمة من مدير عمليات الجمع.</p></section>
<section class="card ai"><h2>ملخص لوحة الأداء لشهر سبتمبر 2026 <span class="tag">محتوى مولَّد بالذكاء الاصطناعي</span></h2>
<p class="s">كتبه «وجيز»، مساعد الذكاء الاصطناعي في رونق، من الجدول الشهري للوحة أ. لم يراجعه أحد بعد.</p>
{''.join(line(i) for i in range(2, 12))}</section>
<section class="card"><h2>من الميدان · مدير عمليات الجمع</h2>
{line(12)}</section>
<p>الأرقام بين الأقواس المربعة هي أرقام العبارات في ملف التأشير <span dir="ltr">summary_markup.xlsx</span>.</p>
"""
    return shell("نشرة رونق الشهرية · سبتمبر 2026", "مسودة للمراجعة قبل النشر", body)
