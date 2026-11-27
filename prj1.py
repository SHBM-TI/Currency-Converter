import subprocess, sys

# Auto-install dependencies
for pkg in ["flask", "requests"]:
    try:
        __import__(pkg)
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])

from flask import Flask, jsonify, request
import requests as req
from datetime import datetime

app = Flask(__name__)
conversion_history = []

HTML = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>Currency Converter</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;600;700&display=swap" rel="stylesheet"/>
<style>
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{--bg:#0d0f1a;--card:#151827;--card2:#1c2035;--border:rgba(255,255,255,0.08);--border2:rgba(255,255,255,0.14);--text:#f0f2ff;--muted:#8b90a8;--accent:#6c63ff;--accent2:#a78bfa;--green:#22d3a5;--red:#f87171;--radius:14px;--radius-sm:8px}
body{font-family:'Inter',sans-serif;background:var(--bg);color:var(--text);min-height:100vh;overflow-x:hidden}
.bg-orbs{position:fixed;inset:0;pointer-events:none;z-index:0;overflow:hidden}
.orb{position:absolute;border-radius:50%;filter:blur(80px);opacity:0.18}
.orb-1{width:500px;height:500px;background:#6c63ff;top:-150px;left:-100px;animation:drift 12s ease-in-out infinite alternate}
.orb-2{width:400px;height:400px;background:#22d3a5;bottom:-100px;right:-80px;animation:drift 15s ease-in-out infinite alternate-reverse}
.orb-3{width:300px;height:300px;background:#f472b6;top:40%;left:50%;animation:drift 10s ease-in-out infinite alternate}
@keyframes drift{from{transform:translate(0,0)}to{transform:translate(30px,20px)}}
.container{position:relative;z-index:1;max-width:720px;margin:0 auto;padding:2rem 1rem 4rem}
.header{text-align:center;margin-bottom:2rem}
.header-icon{font-size:3rem;margin-bottom:.5rem}
.header h1{font-family:'Space Grotesk',sans-serif;font-size:2.2rem;font-weight:700;background:linear-gradient(135deg,#a78bfa,#6c63ff,#22d3a5);-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text}
.subtitle{color:var(--muted);font-size:.95rem;margin-top:.4rem}
.live-badge{display:inline-flex;align-items:center;gap:6px;background:rgba(34,211,165,0.1);border:1px solid rgba(34,211,165,0.25);color:var(--green);font-size:.78rem;padding:4px 12px;border-radius:100px;margin-top:.8rem}
.dot{width:7px;height:7px;border-radius:50%;background:var(--green);animation:pulse 2s infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.3}}
.card{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);padding:1.5rem;margin-bottom:1.5rem}
.currency-row{display:grid;grid-template-columns:1fr 48px 1fr;align-items:end;gap:10px;margin-bottom:1rem}
.currency-field label{display:block;font-size:.75rem;color:var(--muted);margin-bottom:6px;text-transform:uppercase;letter-spacing:.05em}
.select-wrapper{position:relative}
.currency-btn{display:flex;align-items:center;gap:10px;background:var(--card2);border:1px solid var(--border2);border-radius:var(--radius-sm);padding:10px 12px;cursor:pointer;transition:border-color .2s,background .2s}
.currency-btn:hover{border-color:var(--accent);background:#1e2440}
.cur-flag{font-size:1.5rem}
.cur-info{flex:1;min-width:0}
.cur-code{display:block;font-weight:600;font-size:.95rem;color:var(--text)}
.cur-name{display:block;font-size:.72rem;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.chevron{color:var(--muted);font-size:.85rem}
.dropdown{display:none;position:absolute;top:calc(100% + 6px);left:0;right:0;background:#1a1e30;border:1px solid var(--border2);border-radius:var(--radius-sm);z-index:200;max-height:280px;overflow:hidden;box-shadow:0 16px 40px rgba(0,0,0,.5);min-width:200px}
.dropdown.open{display:flex;flex-direction:column}
.dd-search{padding:8px;border-bottom:1px solid var(--border);flex-shrink:0}
.dd-search input{width:100%;background:var(--card2);border:1px solid var(--border2);border-radius:6px;padding:7px 10px;color:var(--text);font-size:.85rem;outline:none}
.dd-search input:focus{border-color:var(--accent)}
.dd-list{overflow-y:auto;flex:1}
.dd-item{display:flex;align-items:center;gap:10px;padding:9px 12px;cursor:pointer;font-size:.85rem;transition:background .15s}
.dd-item:hover{background:rgba(108,99,255,.15)}
.dd-item .di-flag{font-size:1.2rem}
.dd-item .di-code{font-weight:600;min-width:38px;color:var(--text)}
.dd-item .di-name{color:var(--muted);font-size:.8rem}
.swap-btn{width:48px;height:44px;background:rgba(108,99,255,.15);border:1px solid rgba(108,99,255,.3);border-radius:var(--radius-sm);color:var(--accent2);font-size:1.2rem;cursor:pointer;display:flex;align-items:center;justify-content:center;transition:all .3s;align-self:flex-end}
.swap-btn:hover{background:rgba(108,99,255,.3);transform:rotate(180deg)}
.amount-row{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:1rem}
.amount-field label{display:block;font-size:.75rem;color:var(--muted);margin-bottom:6px;text-transform:uppercase;letter-spacing:.05em}
.amount-field input{width:100%;background:var(--card2);border:1px solid var(--border2);border-radius:var(--radius-sm);padding:10px 14px;color:var(--text);font-size:1.05rem;font-weight:500;outline:none;transition:border-color .2s}
.amount-field input:focus{border-color:var(--accent)}
.amount-field input[readonly]{color:var(--green);cursor:default}
.result-box{background:linear-gradient(135deg,rgba(108,99,255,.12),rgba(34,211,165,.08));border:1px solid rgba(108,99,255,.2);border-radius:var(--radius-sm);padding:14px 16px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:1rem}
.result-amount{font-family:'Space Grotesk',sans-serif;font-size:1.6rem;font-weight:700;color:var(--text)}
.result-rate{font-size:.8rem;color:var(--muted);margin-top:2px}
.result-inverse{font-size:.8rem;color:var(--accent2);text-align:right}
.result-time{font-size:.72rem;color:var(--muted);text-align:right;margin-top:2px}
.spinner-row{display:flex;align-items:center;gap:8px;color:var(--muted);font-size:.85rem;margin-bottom:1rem}
.spinner{width:16px;height:16px;border:2px solid var(--border2);border-top-color:var(--accent);border-radius:50%;animation:spin .7s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.error-msg{background:rgba(248,113,113,.1);border:1px solid rgba(248,113,113,.25);color:var(--red);border-radius:var(--radius-sm);padding:10px 14px;font-size:.85rem;margin-bottom:1rem}
.save-btn{width:100%;padding:12px;background:linear-gradient(135deg,#6c63ff,#a78bfa);border:none;border-radius:var(--radius-sm);color:#fff;font-size:.95rem;font-weight:600;cursor:pointer;transition:opacity .2s,transform .1s}
.save-btn:hover{opacity:.9;transform:translateY(-1px)}
.save-btn:active{transform:scale(.98)}
.section-header{display:flex;align-items:center;justify-content:space-between;margin-bottom:.75rem}
.section-header h2{font-family:'Space Grotesk',sans-serif;font-size:1rem;font-weight:600;color:var(--text)}
.clear-btn{background:rgba(248,113,113,.1);border:1px solid rgba(248,113,113,.2);color:var(--red);font-size:.8rem;padding:5px 12px;border-radius:100px;cursor:pointer;transition:background .2s}
.clear-btn:hover{background:rgba(248,113,113,.2)}
.history-container{display:flex;flex-direction:column;gap:8px}
.empty-state{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);padding:2.5rem;text-align:center;color:var(--muted)}
.empty-icon{font-size:2.5rem;margin-bottom:.5rem}
.empty-state p{font-size:.95rem;font-weight:500}
.empty-state small{font-size:.8rem;opacity:.7}
.history-item{background:var(--card);border:1px solid var(--border);border-radius:var(--radius-sm);padding:12px 16px;display:flex;align-items:center;justify-content:space-between;gap:10px;animation:slideIn .25s ease}
@keyframes slideIn{from{opacity:0;transform:translateY(-8px)}to{opacity:1;transform:none}}
.hi-left{display:flex;align-items:center;gap:12px;flex:1;min-width:0}
.hi-flags{font-size:1.3rem;white-space:nowrap}
.hi-details{flex:1;min-width:0}
.hi-amounts{font-size:.9rem;font-weight:500;color:var(--text);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hi-amounts .arrow{color:var(--muted);margin:0 4px}
.hi-amounts .to-val{color:var(--green)}
.hi-meta{font-size:.73rem;color:var(--muted);margin-top:2px}
.hi-delete{background:none;border:none;color:var(--muted);cursor:pointer;font-size:1rem;padding:4px 6px;border-radius:4px;transition:color .2s,background .2s;flex-shrink:0}
.hi-delete:hover{color:var(--red);background:rgba(248,113,113,.1)}
::-webkit-scrollbar{width:5px}
::-webkit-scrollbar-track{background:transparent}
::-webkit-scrollbar-thumb{background:rgba(255,255,255,.1);border-radius:99px}
@media(max-width:520px){.currency-row{grid-template-columns:1fr 42px 1fr;gap:6px}.header h1{font-size:1.6rem}.result-amount{font-size:1.3rem}.amount-row{grid-template-columns:1fr}}
</style>
</head>
<body>
<div class="bg-orbs"><div class="orb orb-1"></div><div class="orb orb-2"></div><div class="orb orb-3"></div></div>
<div class="container">
  <header class="header">
    <div class="header-icon">💱</div>
    <h1>Currency Converter</h1>
    <p class="subtitle">Live rates · 110+ currencies worldwide</p>
    <div class="live-badge"><span class="dot"></span> Live Exchange Rates</div>
  </header>
  <div class="card">
    <div class="currency-row">
      <div class="currency-field">
        <label>From</label>
        <div class="select-wrapper" id="wrap-from">
          <div class="currency-btn" id="btn-from" onclick="toggleDropdown('from')">
            <span class="cur-flag" id="flag-from">🇺🇸</span>
            <div class="cur-info"><span class="cur-code" id="code-from">USD</span><span class="cur-name" id="name-from">US Dollar</span></div>
            <span class="chevron">▾</span>
          </div>
          <div class="dropdown" id="dd-from">
            <div class="dd-search"><input type="text" id="search-from" placeholder="🔍 Search…" oninput="filterList('from',this.value)"/></div>
            <div class="dd-list" id="list-from"></div>
          </div>
        </div>
      </div>
      <button class="swap-btn" id="swap-btn" onclick="swapCurrencies()" title="Swap">⇄</button>
      <div class="currency-field">
        <label>To</label>
        <div class="select-wrapper" id="wrap-to">
          <div class="currency-btn" id="btn-to" onclick="toggleDropdown('to')">
            <span class="cur-flag" id="flag-to">🇮🇳</span>
            <div class="cur-info"><span class="cur-code" id="code-to">INR</span><span class="cur-name" id="name-to">Indian Rupee</span></div>
            <span class="chevron">▾</span>
          </div>
          <div class="dropdown" id="dd-to">
            <div class="dd-search"><input type="text" id="search-to" placeholder="🔍 Search…" oninput="filterList('to',this.value)"/></div>
            <div class="dd-list" id="list-to"></div>
          </div>
        </div>
      </div>
    </div>
    <div class="amount-row">
      <div class="amount-field"><label>Amount</label><input type="number" id="amount" value="1" min="0" step="any" oninput="triggerConvert()"/></div>
      <div class="amount-field"><label>Result</label><input type="text" id="result-field" readonly placeholder="—"/></div>
    </div>
    <div class="result-box">
      <div><div class="result-amount" id="result-amount">—</div><div class="result-rate" id="result-rate">Enter amount to convert</div></div>
      <div><div class="result-inverse" id="result-inverse"></div><div class="result-time" id="result-time"></div></div>
    </div>
    <div class="spinner-row" id="spinner-row" style="display:none"><div class="spinner"></div><span>Fetching live rates…</span></div>
    <div class="error-msg" id="error-msg" style="display:none"></div>
    <button class="save-btn" onclick="saveToHistory()">📌 Save to History</button>
  </div>
  <div class="section-header">
    <h2>🕐 Conversion History</h2>
    <button class="clear-btn" onclick="clearAllHistory()">🗑 Clear All</button>
  </div>
  <div class="history-container" id="history-container">
    <div class="empty-state" id="empty-state"><div class="empty-icon">🕓</div><p>No conversions saved yet</p><small>Convert something and hit "Save to History"</small></div>
  </div>
</div>
<script>
const CURRENCIES={USD:{name:"US Dollar",flag:"🇺🇸"},EUR:{name:"Euro",flag:"🇪🇺"},INR:{name:"Indian Rupee",flag:"🇮🇳"},GBP:{name:"British Pound",flag:"🇬🇧"},JPY:{name:"Japanese Yen",flag:"🇯🇵"},AUD:{name:"Australian Dollar",flag:"🇦🇺"},CAD:{name:"Canadian Dollar",flag:"🇨🇦"},CHF:{name:"Swiss Franc",flag:"🇨🇭"},CNY:{name:"Chinese Yuan",flag:"🇨🇳"},HKD:{name:"Hong Kong Dollar",flag:"🇭🇰"},SGD:{name:"Singapore Dollar",flag:"🇸🇬"},SEK:{name:"Swedish Krona",flag:"🇸🇪"},NOK:{name:"Norwegian Krone",flag:"🇳🇴"},DKK:{name:"Danish Krone",flag:"🇩🇰"},NZD:{name:"New Zealand Dollar",flag:"🇳🇿"},MXN:{name:"Mexican Peso",flag:"🇲🇽"},BRL:{name:"Brazilian Real",flag:"🇧🇷"},ZAR:{name:"South African Rand",flag:"🇿🇦"},RUB:{name:"Russian Ruble",flag:"🇷🇺"},KRW:{name:"South Korean Won",flag:"🇰🇷"},TRY:{name:"Turkish Lira",flag:"🇹🇷"},IDR:{name:"Indonesian Rupiah",flag:"🇮🇩"},MYR:{name:"Malaysian Ringgit",flag:"🇲🇾"},THB:{name:"Thai Baht",flag:"🇹🇭"},PHP:{name:"Philippine Peso",flag:"🇵🇭"},PLN:{name:"Polish Zloty",flag:"🇵🇱"},CZK:{name:"Czech Koruna",flag:"🇨🇿"},HUF:{name:"Hungarian Forint",flag:"🇭🇺"},ILS:{name:"Israeli Shekel",flag:"🇮🇱"},AED:{name:"UAE Dirham",flag:"🇦🇪"},SAR:{name:"Saudi Riyal",flag:"🇸🇦"},QAR:{name:"Qatari Riyal",flag:"🇶🇦"},KWD:{name:"Kuwaiti Dinar",flag:"🇰🇼"},BHD:{name:"Bahraini Dinar",flag:"🇧🇭"},OMR:{name:"Omani Rial",flag:"🇴🇲"},JOD:{name:"Jordanian Dinar",flag:"🇯🇴"},EGP:{name:"Egyptian Pound",flag:"🇪🇬"},NGN:{name:"Nigerian Naira",flag:"🇳🇬"},KES:{name:"Kenyan Shilling",flag:"🇰🇪"},GHS:{name:"Ghanaian Cedi",flag:"🇬🇭"},TZS:{name:"Tanzanian Shilling",flag:"🇹🇿"},ETB:{name:"Ethiopian Birr",flag:"🇪🇹"},MAD:{name:"Moroccan Dirham",flag:"🇲🇦"},DZD:{name:"Algerian Dinar",flag:"🇩🇿"},PKR:{name:"Pakistani Rupee",flag:"🇵🇰"},BDT:{name:"Bangladeshi Taka",flag:"🇧🇩"},LKR:{name:"Sri Lankan Rupee",flag:"🇱🇰"},NPR:{name:"Nepalese Rupee",flag:"🇳🇵"},MMK:{name:"Myanmar Kyat",flag:"🇲🇲"},VND:{name:"Vietnamese Dong",flag:"🇻🇳"},KHR:{name:"Cambodian Riel",flag:"🇰🇭"},MNT:{name:"Mongolian Tugrik",flag:"🇲🇳"},KZT:{name:"Kazakhstani Tenge",flag:"🇰🇿"},UZS:{name:"Uzbekistani Som",flag:"🇺🇿"},AZN:{name:"Azerbaijani Manat",flag:"🇦🇿"},GEL:{name:"Georgian Lari",flag:"🇬🇪"},UAH:{name:"Ukrainian Hryvnia",flag:"🇺🇦"},RON:{name:"Romanian Leu",flag:"🇷🇴"},BGN:{name:"Bulgarian Lev",flag:"🇧🇬"},RSD:{name:"Serbian Dinar",flag:"🇷🇸"},ISK:{name:"Icelandic Krona",flag:"🇮🇸"},HNL:{name:"Honduran Lempira",flag:"🇭🇳"},GTQ:{name:"Guatemalan Quetzal",flag:"🇬🇹"},CRC:{name:"Costa Rican Colon",flag:"🇨🇷"},COP:{name:"Colombian Peso",flag:"🇨🇴"},PEN:{name:"Peruvian Sol",flag:"🇵🇪"},CLP:{name:"Chilean Peso",flag:"🇨🇱"},ARS:{name:"Argentine Peso",flag:"🇦🇷"},BOB:{name:"Bolivian Boliviano",flag:"🇧🇴"},UYU:{name:"Uruguayan Peso",flag:"🇺🇾"},DOP:{name:"Dominican Peso",flag:"🇩🇴"},JMD:{name:"Jamaican Dollar",flag:"🇯🇲"},TTD:{name:"T&T Dollar",flag:"🇹🇹"},XOF:{name:"West African CFA",flag:"🇸🇳"},XAF:{name:"Central African CFA",flag:"🇨🇲"},MZN:{name:"Mozambican Metical",flag:"🇲🇿"},ZMW:{name:"Zambian Kwacha",flag:"🇿🇲"},UGX:{name:"Ugandan Shilling",flag:"🇺🇬"},RWF:{name:"Rwandan Franc",flag:"🇷🇼"},BWP:{name:"Botswanan Pula",flag:"🇧🇼"},MUR:{name:"Mauritian Rupee",flag:"🇲🇺"},MVR:{name:"Maldivian Rufiyaa",flag:"🇲🇻"},AFN:{name:"Afghan Afghani",flag:"🇦🇫"},IQD:{name:"Iraqi Dinar",flag:"🇮🇶"},TWD:{name:"Taiwan Dollar",flag:"🇹🇼"},FJD:{name:"Fijian Dollar",flag:"🇫🇯"},PGK:{name:"Papua New Guinean Kina",flag:"🇵🇬"},WST:{name:"Samoan Tala",flag:"🇼🇸"},SBD:{name:"Solomon Islands Dollar",flag:"🇸🇧"},BMD:{name:"Bermudian Dollar",flag:"🇧🇲"},XCD:{name:"East Caribbean Dollar",flag:"🇦🇬"},ALL:{name:"Albanian Lek",flag:"🇦🇱"},BAM:{name:"Bosnia Mark",flag:"🇧🇦"},MKD:{name:"Macedonian Denar",flag:"🇲🇰"},MDL:{name:"Moldovan Leu",flag:"🇲🇩"},AMD:{name:"Armenian Dram",flag:"🇦🇲"},BYN:{name:"Belarusian Ruble",flag:"🇧🇾"},KGS:{name:"Kyrgyzstani Som",flag:"🇰🇬"},TJS:{name:"Tajikistani Somoni",flag:"🇹🇯"},TMT:{name:"Turkmenistani Manat",flag:"🇹🇲"},TOP:{name:"Tongan Paʻanga",flag:"🇹🇴"},LBP:{name:"Lebanese Pound",flag:"🇱🇧"},YER:{name:"Yemeni Rial",flag:"🇾🇪"},SCR:{name:"Seychellois Rupee",flag:"🇸🇨"},MWK:{name:"Malawian Kwacha",flag:"🇲🇼"},SZL:{name:"Swazi Lilangeni",flag:"🇸🇿"},HTG:{name:"Haitian Gourde",flag:"🇭🇹"},BBD:{name:"Barbadian Dollar",flag:"🇧🇧"},LAK:{name:"Lao Kip",flag:"🇱🇦"}};
let selectedFrom='USD',selectedTo='INR',lastResult=null,convertTimeout=null,swapRot=0;
function buildList(side,filter=''){const fl=filter.toLowerCase();const ul=document.getElementById('list-'+side);ul.innerHTML=Object.entries(CURRENCIES).filter(([c,i])=>!fl||c.toLowerCase().includes(fl)||i.name.toLowerCase().includes(fl)).map(([c,i])=>`<div class="dd-item" onclick="selectCurrency('${side}','${c}')"><span class="di-flag">${i.flag}</span><span class="di-code">${c}</span><span class="di-name">${i.name}</span></div>`).join('')}
function filterList(side,val){buildList(side,val)}
function toggleDropdown(side){const dd=document.getElementById('dd-'+side);const other=side==='from'?'to':'from';document.getElementById('dd-'+other).classList.remove('open');const isOpen=dd.classList.toggle('open');if(isOpen){buildList(side);document.getElementById('search-'+side).value='';setTimeout(()=>document.getElementById('search-'+side).focus(),50)}}
function selectCurrency(side,code){const info=CURRENCIES[code];if(!info)return;if(side==='from')selectedFrom=code;else selectedTo=code;document.getElementById('flag-'+side).textContent=info.flag;document.getElementById('code-'+side).textContent=code;document.getElementById('name-'+side).textContent=info.name;document.getElementById('dd-'+side).classList.remove('open');doConvert()}
document.addEventListener('click',e=>{['from','to'].forEach(s=>{if(!document.getElementById('wrap-'+s).contains(e.target))document.getElementById('dd-'+s).classList.remove('open')})});
function swapCurrencies(){[selectedFrom,selectedTo]=[selectedTo,selectedFrom];['flag','code','name'].forEach(k=>{const a=document.getElementById(k+'-from').textContent;document.getElementById(k+'-from').textContent=document.getElementById(k+'-to').textContent;document.getElementById(k+'-to').textContent=a});swapRot+=180;document.getElementById('swap-btn').style.transform=`rotate(${swapRot}deg)`;doConvert()}
function triggerConvert(){clearTimeout(convertTimeout);convertTimeout=setTimeout(doConvert,400)}
async function doConvert(){const amount=parseFloat(document.getElementById('amount').value);if(isNaN(amount)||amount<0)return;setLoading(true);setError('');try{const res=await fetch(`/api/convert?from=${selectedFrom}&to=${selectedTo}&amount=${amount}`);const data=await res.json();if(data.error){setError(data.error);setLoading(false);return}lastResult=data;const toInfo=CURRENCIES[selectedTo];document.getElementById('result-field').value=data.result.toLocaleString(undefined,{minimumFractionDigits:2,maximumFractionDigits:6});document.getElementById('result-amount').textContent=`${toInfo.flag} ${data.result.toLocaleString(undefined,{minimumFractionDigits:2,maximumFractionDigits:4})} ${selectedTo}`;document.getElementById('result-rate').textContent=`1 ${selectedFrom} = ${data.rate.toFixed(4)} ${selectedTo}`;document.getElementById('result-inverse').textContent=`1 ${selectedTo} = ${data.inverse_rate.toFixed(4)} ${selectedFrom}`;document.getElementById('result-time').textContent=`Updated: ${data.timestamp}`}catch(err){setError('Failed to fetch rates. Check your connection.')}setLoading(false)}
function setLoading(on){document.getElementById('spinner-row').style.display=on?'flex':'none'}
function setError(msg){const el=document.getElementById('error-msg');el.style.display=msg?'block':'none';el.textContent=msg}
async function saveToHistory(){if(!lastResult){alert('Please convert first!');return}const fromInfo=CURRENCIES[selectedFrom];const toInfo=CURRENCIES[selectedTo];const entry={from:selectedFrom,to:selectedTo,fromFlag:fromInfo.flag,toFlag:toInfo.flag,fromName:fromInfo.name,toName:toInfo.name,amount:lastResult.amount,result:lastResult.result,rate:lastResult.rate};try{const res=await fetch('/api/history',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(entry)});const data=await res.json();prependHistoryItem(data.entry)}catch(e){alert('Could not save.')}}
function prependHistoryItem(h){const container=document.getElementById('history-container');const empty=document.getElementById('empty-state');if(empty)empty.remove();const div=document.createElement('div');div.className='history-item';div.id='hi-'+h.id;div.innerHTML=`<div class="hi-left"><span class="hi-flags">${h.fromFlag} → ${h.toFlag}</span><div class="hi-details"><div class="hi-amounts">${h.amount.toLocaleString()} ${h.from}<span class="arrow">→</span><span class="to-val">${parseFloat(h.result).toLocaleString(undefined,{minimumFractionDigits:2,maximumFractionDigits:4})} ${h.to}</span></div><div class="hi-meta">Rate: 1 ${h.from} = ${parseFloat(h.rate).toFixed(4)} ${h.to} · ${h.saved_at}</div></div></div><button class="hi-delete" onclick="deleteHistoryItem(${h.id})" title="Remove">✕</button>`;container.prepend(div)}
async function deleteHistoryItem(id){try{await fetch('/api/history/'+id,{method:'DELETE'});const el=document.getElementById('hi-'+id);if(el)el.remove();if(!document.querySelector('.history-item'))showEmptyState()}catch(e){}}
async function clearAllHistory(){if(!confirm('Clear all history?'))return;try{await fetch('/api/history',{method:'DELETE'});document.querySelectorAll('.history-item').forEach(el=>el.remove());showEmptyState()}catch(e){}}
function showEmptyState(){const c=document.getElementById('history-container');if(!document.getElementById('empty-state'))c.innerHTML='<div class="empty-state" id="empty-state"><div class="empty-icon">🕓</div><p>No conversions saved yet</p><small>Convert something and hit "Save to History"</small></div>'}
async function loadHistory(){try{const res=await fetch('/api/history');const data=await res.json();data.forEach(h=>prependHistoryItem(h))}catch(e){}}
buildList('from');buildList('to');doConvert();loadHistory();
</script>
</body>
</html>'''

CURRENCIES = {
    "USD": {"name": "US Dollar", "flag": "🇺🇸"}, "EUR": {"name": "Euro", "flag": "🇪🇺"},
    "INR": {"name": "Indian Rupee", "flag": "🇮🇳"}, "GBP": {"name": "British Pound", "flag": "🇬🇧"},
    "JPY": {"name": "Japanese Yen", "flag": "🇯🇵"}, "AUD": {"name": "Australian Dollar", "flag": "🇦🇺"},
    "CAD": {"name": "Canadian Dollar", "flag": "🇨🇦"}, "CHF": {"name": "Swiss Franc", "flag": "🇨🇭"},
    "CNY": {"name": "Chinese Yuan", "flag": "🇨🇳"}, "HKD": {"name": "Hong Kong Dollar", "flag": "🇭🇰"},
    "SGD": {"name": "Singapore Dollar", "flag": "🇸🇬"}, "SEK": {"name": "Swedish Krona", "flag": "🇸🇪"},
    "NOK": {"name": "Norwegian Krone", "flag": "🇳🇴"}, "DKK": {"name": "Danish Krone", "flag": "🇩🇰"},
    "NZD": {"name": "New Zealand Dollar", "flag": "🇳🇿"}, "MXN": {"name": "Mexican Peso", "flag": "🇲🇽"},
    "BRL": {"name": "Brazilian Real", "flag": "🇧🇷"}, "ZAR": {"name": "South African Rand", "flag": "🇿🇦"},
    "RUB": {"name": "Russian Ruble", "flag": "🇷🇺"}, "KRW": {"name": "South Korean Won", "flag": "🇰🇷"},
    "TRY": {"name": "Turkish Lira", "flag": "🇹🇷"}, "IDR": {"name": "Indonesian Rupiah", "flag": "🇮🇩"},
    "MYR": {"name": "Malaysian Ringgit", "flag": "🇲🇾"}, "THB": {"name": "Thai Baht", "flag": "🇹🇭"},
    "PHP": {"name": "Philippine Peso", "flag": "🇵🇭"}, "PLN": {"name": "Polish Zloty", "flag": "🇵🇱"},
    "CZK": {"name": "Czech Koruna", "flag": "🇨🇿"}, "HUF": {"name": "Hungarian Forint", "flag": "🇭🇺"},
    "ILS": {"name": "Israeli Shekel", "flag": "🇮🇱"}, "AED": {"name": "UAE Dirham", "flag": "🇦🇪"},
    "SAR": {"name": "Saudi Riyal", "flag": "🇸🇦"}, "QAR": {"name": "Qatari Riyal", "flag": "🇶🇦"},
    "KWD": {"name": "Kuwaiti Dinar", "flag": "🇰🇼"}, "BHD": {"name": "Bahraini Dinar", "flag": "🇧🇭"},
    "OMR": {"name": "Omani Rial", "flag": "🇴🇲"}, "JOD": {"name": "Jordanian Dinar", "flag": "🇯🇴"},
    "EGP": {"name": "Egyptian Pound", "flag": "🇪🇬"}, "NGN": {"name": "Nigerian Naira", "flag": "🇳🇬"},
    "KES": {"name": "Kenyan Shilling", "flag": "🇰🇪"}, "GHS": {"name": "Ghanaian Cedi", "flag": "🇬🇭"},
    "MAD": {"name": "Moroccan Dirham", "flag": "🇲🇦"}, "DZD": {"name": "Algerian Dinar", "flag": "🇩🇿"},
    "PKR": {"name": "Pakistani Rupee", "flag": "🇵🇰"}, "BDT": {"name": "Bangladeshi Taka", "flag": "🇧🇩"},
    "LKR": {"name": "Sri Lankan Rupee", "flag": "🇱🇰"}, "NPR": {"name": "Nepalese Rupee", "flag": "🇳🇵"},
    "VND": {"name": "Vietnamese Dong", "flag": "🇻🇳"}, "KHR": {"name": "Cambodian Riel", "flag": "🇰🇭"},
    "KZT": {"name": "Kazakhstani Tenge", "flag": "🇰🇿"}, "AZN": {"name": "Azerbaijani Manat", "flag": "🇦🇿"},
    "GEL": {"name": "Georgian Lari", "flag": "🇬🇪"}, "UAH": {"name": "Ukrainian Hryvnia", "flag": "🇺🇦"},
    "RON": {"name": "Romanian Leu", "flag": "🇷🇴"}, "BGN": {"name": "Bulgarian Lev", "flag": "🇧🇬"},
    "RSD": {"name": "Serbian Dinar", "flag": "🇷🇸"}, "ISK": {"name": "Icelandic Krona", "flag": "🇮🇸"},
    "COP": {"name": "Colombian Peso", "flag": "🇨🇴"}, "PEN": {"name": "Peruvian Sol", "flag": "🇵🇪"},
    "CLP": {"name": "Chilean Peso", "flag": "🇨🇱"}, "ARS": {"name": "Argentine Peso", "flag": "🇦🇷"},
    "UYU": {"name": "Uruguayan Peso", "flag": "🇺🇾"}, "DOP": {"name": "Dominican Peso", "flag": "🇩🇴"},
    "TWD": {"name": "Taiwan Dollar", "flag": "🇹🇼"}, "FJD": {"name": "Fijian Dollar", "flag": "🇫🇯"},
    "XOF": {"name": "West African CFA", "flag": "🇸🇳"}, "XAF": {"name": "Central African CFA", "flag": "🇨🇲"},
    "MZN": {"name": "Mozambican Metical", "flag": "🇲🇿"}, "ZMW": {"name": "Zambian Kwacha", "flag": "🇿🇲"},
    "UGX": {"name": "Ugandan Shilling", "flag": "🇺🇬"}, "RWF": {"name": "Rwandan Franc", "flag": "🇷🇼"},
    "BWP": {"name": "Botswanan Pula", "flag": "🇧🇼"}, "MUR": {"name": "Mauritian Rupee", "flag": "🇲🇺"},
    "MVR": {"name": "Maldivian Rufiyaa", "flag": "🇲🇻"}, "IQD": {"name": "Iraqi Dinar", "flag": "🇮🇶"},
    "MMK": {"name": "Myanmar Kyat", "flag": "🇲🇲"}, "MNT": {"name": "Mongolian Tugrik", "flag": "🇲🇳"},
    "LAK": {"name": "Lao Kip", "flag": "🇱🇦"}, "KGS": {"name": "Kyrgyzstani Som", "flag": "🇰🇬"},
    "GTQ": {"name": "Guatemalan Quetzal", "flag": "🇬🇹"}, "HNL": {"name": "Honduran Lempira", "flag": "🇭🇳"},
    "TTD": {"name": "T&T Dollar", "flag": "🇹🇹"}, "JMD": {"name": "Jamaican Dollar", "flag": "🇯🇲"},
    "BBD": {"name": "Barbadian Dollar", "flag": "🇧🇧"}, "HTG": {"name": "Haitian Gourde", "flag": "🇭🇹"},
    "SCR": {"name": "Seychellois Rupee", "flag": "🇸🇨"}, "MWK": {"name": "Malawian Kwacha", "flag": "🇲🇼"},
    "SZL": {"name": "Swazi Lilangeni", "flag": "🇸🇿"}, "AFN": {"name": "Afghan Afghani", "flag": "🇦🇫"},
    "ALL": {"name": "Albanian Lek", "flag": "🇦🇱"}, "AMD": {"name": "Armenian Dram", "flag": "🇦🇲"},
    "BYN": {"name": "Belarusian Ruble", "flag": "🇧🇾"}, "MDL": {"name": "Moldovan Leu", "flag": "🇲🇩"},
    "MKD": {"name": "Macedonian Denar", "flag": "🇲🇰"}, "BAM": {"name": "Bosnia Mark", "flag": "🇧🇦"},
    "TJS": {"name": "Tajikistani Somoni", "flag": "🇹🇯"}, "TMT": {"name": "Turkmenistani Manat", "flag": "🇹🇲"},
    "UZS": {"name": "Uzbekistani Som", "flag": "🇺🇿"}, "TOP": {"name": "Tongan Paʻanga", "flag": "🇹🇴"},
    "WST": {"name": "Samoan Tala", "flag": "🇼🇸"}, "SBD": {"name": "Solomon Islands Dollar", "flag": "🇸🇧"},
    "PGK": {"name": "Papua New Guinean Kina", "flag": "🇵🇬"}, "BMD": {"name": "Bermudian Dollar", "flag": "🇧🇲"},
    "XCD": {"name": "East Caribbean Dollar", "flag": "🇦🇬"}, "LBP": {"name": "Lebanese Pound", "flag": "🇱🇧"},
    "YER": {"name": "Yemeni Rial", "flag": "🇾🇪"}, "ETB": {"name": "Ethiopian Birr", "flag": "🇪🇹"},
    "TZS": {"name": "Tanzanian Shilling", "flag": "🇹🇿"}, "CRC": {"name": "Costa Rican Colon", "flag": "🇨🇷"},
    "BOB": {"name": "Bolivian Boliviano", "flag": "🇧🇴"},
}

@app.route("/")
def index():
    return HTML

@app.route("/api/convert")
def convert():
    from_cur = request.args.get("from", "USD").upper()
    to_cur   = request.args.get("to", "INR").upper()
    amount   = float(request.args.get("amount", 1))
    try:
        r = req.get(f"https://api.exchangerate-api.com/v4/latest/{from_cur}", timeout=5)
        data = r.json()
        rate = data["rates"].get(to_cur)
        if rate is None:
            return jsonify({"error": f"Currency {to_cur} not found"}), 400
        return jsonify({
            "from": from_cur, "to": to_cur,
            "amount": amount, "result": round(amount * rate, 6),
            "rate": rate, "inverse_rate": round(1 / rate, 6),
            "timestamp": datetime.now().strftime("%d %b %Y, %I:%M %p")
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/history", methods=["GET"])
def get_history():
    return jsonify(conversion_history)

@app.route("/api/history", methods=["POST"])
def add_history():
    data = request.json
    data["id"] = len(conversion_history) + 1
    data["saved_at"] = datetime.now().strftime("%d %b %Y, %I:%M %p")
    conversion_history.insert(0, data)
    if len(conversion_history) > 50:
        conversion_history.pop()
    return jsonify({"status": "saved", "entry": data})

@app.route("/api/history/<int:entry_id>", methods=["DELETE"])
def delete_history(entry_id):
    global conversion_history
    conversion_history = [h for h in conversion_history if h.get("id") != entry_id]
    return jsonify({"status": "deleted"})

@app.route("/api/history", methods=["DELETE"])
def clear_history():
    conversion_history.clear()
    return jsonify({"status": "cleared"})

if __name__ == "__main__":
    import webbrowser, threading
    print("\n✅ Currency Converter is starting...")
    print("🌐 Opening at: http://127.0.0.1:5000\n")
    threading.Timer(1.2, lambda: webbrowser.open("http://127.0.0.1:5000")).start()
    app.run(debug=False)