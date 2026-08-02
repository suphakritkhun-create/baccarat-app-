import streamlit as st
from collections import Counter

st.set_page_config(page_title="Baccarat Ultimate Analyzer V3", layout="wide", initial_sidebar_state="expanded")

# --- 1. State Management ---
if 'history' not in st.session_state:
    st.session_state.history = []
if 'base_bet' not in st.session_state:
    st.session_state.base_bet = 50
if 'step_1324' not in st.session_state:
    st.session_state.step_1324 = 0

# --- 2. Core Logic & Algorithms ---

def build_big_road(history):
    clean = [x for x in history if x != 'T']
    if not clean: return []
    
    road = []
    current_col = [clean[0]]
    for i in range(1, len(clean)):
        if clean[i] == clean[i-1]:
            current_col.append(clean[i])
        else:
            road.append(current_col)
            current_col = [clean[i]]
    road.append(current_col)
    return road

def analyze_ebook_rules(history):
    road = build_big_road(history)
    if not road: return "รอข้อมูลเค้าไพ่..."
    
    lengths = [len(col) for col in road]
    last_color = road[-1][0]
    opp_color = '🔵 Player (น้ำเงิน)' if last_color == 'B' else '🔴 Banker (แดง)'
    curr_color_str = '🔴 Banker (แดง)' if last_color == 'B' else '🔵 Player (น้ำเงิน)'
    
    signals = []
    
    # กฎข้อ 6: ปิงปองเฉลี่ยออกเสมอ
    if lengths[-1] >= 4 or (len(lengths) >= 5 and all(x == 1 for x in lengths[-5:])):
        signals.append("🎯 **กฎข้อ 6 (ระวังเสมอ):** มังกรยาวหรือปิงปองยาว มักมีเสมอแทรก แนะนำให้ติด Tie ไว้บ้าง")
        
    # กฎข้อ 1 & 9: ปิงปองไม่เคยออกแถว / ปิงปองตีคู่ (รอจังหวะหลุดปิงปองแล้วย้ำ)
    if len(lengths) >= 4 and lengths[-4:-1] == [1, 1, 1] and lengths[-1] == 2:
        signals.append(f"🔥 **กฎข้อ 1 & 9 (ปิงปองตีคู่):** ปิงปองหลุดเป็น 2 เม็ดแล้ว แนะนำย้ำ **{curr_color_str}** ต่อ (ลุ้นแถวยาว)")
        
    # กฎข้อ 2 & 3: ปิงปองตัว L / รอสวนสี (ทิ้งช่วงยาวแล้วปิงปองสั้นๆ ให้สวน)
    if len(lengths) >= 4 and lengths[-4] >= 3 and lengths[-3:-1] == [1, 1] and lengths[-1] == 1:
        signals.append(f"⚠️ **กฎข้อ 2 & 3 (ปิงปองตัว L):** เตรียมแทงสวน! แนะนำ **{opp_color}** ในไม้ต่อไป")
         
    # กฎข้อ 7: ปิงปอง 3-2-2
    if len(lengths) >= 3 and lengths[-3:] == [3, 2, 2]:
        signals.append(f"📊 **กฎข้อ 7 (สูตร 322):** เข้าแพทเทิร์น 3-2-2 แนะนำแทงตาม **{curr_color_str}**")
        
    # กฎข้อ 5: ปิงปองรอพลิกสี
    if len(lengths) >= 3 and lengths[-3:-1] == [3, 1] and lengths[-1] == 1:
        signals.append(f"🔄 **กฎข้อ 5 (ปิงปองรอพลิก):** แถวก่อนหน้ายาว แล้วมาสั้น แนะนำแทงสวนเป็น **{opp_color}**")

    if not signals:
        return "✅ ยังไม่เข้าสูตรจากตำรา E-Book (รอจังหวะ)..."
        
    return "\n\n".join(signals)

def analyze_pattern_matching(history):
    clean = [x for x in history if x != 'T']
    if len(clean) < 4: return "รอเก็บข้อมูล..."
    last_3 = clean[-3:]
    next_results = []
    
    for i in range(len(clean) - 3):
        if clean[i:i+3] == last_3:
            next_results.append(clean[i+3])
            
    if not next_results: return "ไม่เคยเกิดรูปแบบ 3 ตัวนี้ในขอนนี้"
        
    counts = Counter(next_results)
    most_common = counts.most_common(1)[0]
    color = "🔴 Banker" if most_common[0] == 'B' else "🔵 Player"
    accuracy = (most_common[1] / len(next_results)) * 100
    return f"ความจำขอน: **{color}** (เคยเกิด {len(next_results)} ครั้ง, ความแม่นยำ {accuracy:.0f}%)"

# --- 3. UI & Dashboard ---
st.title("🃏 Baccarat Ultimate Analyzer V3 (E-Book Rules Edition)")
st.markdown("อัปเกรดระบบ: ผสาน **9 กฎเค้าไพ่ปิงปองขั้นสูง** จากตำรา (เช่น ปิงปองตัว L, 322, รอสวนสี) พร้อมระบบเดินเงิน 1-3-2-4")

# Input Section
st.subheader("📌 ป้อนผลลัพธ์ไพ่ล่าสุด")
col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    if st.button("🔴 แดง (Banker)", use_container_width=True, type="primary"): st.session_state.history.append('B')
with col2:
    if st.button("🔵 น้ำเงิน (Player)", use_container_width=True, type="primary"): st.session_state.history.append('P')
with col3:
    if st.button("🟢 เสมอ (Tie)", use_container_width=True): st.session_state.history.append('T')
with col4:
    if st.button("↩️ ย้อนกลับ", use_container_width=True): 
        if st.session_state.history: st.session_state.history.pop()
with col5:
    if st.button("🗑️ ล้างกระดาน", use_container_width=True): 
        st.session_state.history = []
        st.session_state.step_1324 = 0

st.divider()

if st.session_state.history:
    st.write(f"**ประวัติการออก ({len(st.session_state.history)} ตา):** ", " - ".join(st.session_state.history))
    
    # Dashboard Layout
    colA, colB = st.columns([2, 1])
    
    with colA:
        st.subheader("🧠 สัญญาณวิเคราะห์จากตำรา (E-Book Rules)")
        ebook_signal = analyze_ebook_rules(st.session_state.history)
        st.info(ebook_signal)
        
        st.subheader("🤖 สัญญาณ AI พื้นฐาน (วิเคราะห์จากอดีตในขอน)")
        st.success(analyze_pattern_matching(st.session_state.history))
        
    with colB:
        st.subheader("💰 ระบบเดินเงิน 1-3-2-4")
        st.number_input("ตั้งค่าเงินเริ่มต้น (1 หน่วย):", min_value=10, value=st.session_state.base_bet, key="base_bet")
        
        steps = [1, 3, 2, 4]
        current_multiplier = steps[st.session_state.step_1324]
        current_bet = st.session_state.base_bet * current_multiplier
        
        st.error(f"### ไม้ต่อไปลง: {current_bet} บาท")
        st.write(f"*(คุณกำลังอยู่ใน Step ที่ {st.session_state.step_1324 + 1}/4)*")
        
        c1, c2 = st.columns(2)
        with c1:
            if st.button("✅ ไม้ที่แล้ว 'ชนะ'", use_container_width=True):
                if st.session_state.step_1324 < 3: st.session_state.step_1324 += 1
                else: st.session_state.step_1324 = 0
                st.rerun()
        with c2:
            if st.button("❌ ไม้ที่แล้ว 'แพ้'", use_container_width=True):
                st.session_state.step_1324 = 0
                st.rerun()
else:
    st.info("👆 กรุณากดปุ่ม 🔴 แดง / 🔵 น้ำเงิน / 🟢 เสมอ ด้านบน เพื่อเริ่มวิเคราะห์")
