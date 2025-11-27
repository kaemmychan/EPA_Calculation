import streamlit as st
import pandas as pd
import io
import numpy as np

# ตั้งค่าหน้าเว็บ
st.set_page_config(
    page_title="EPA Calculator",
    page_icon="🧪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS สำหรับความสวยงาม
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stButton>button {
        width: 100%;
        background-color: #4CAF50;
        color: white;
        padding: 0.5rem;
        font-size: 1.1rem;
        border-radius: 8px;
        border: none;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        background-color: #45a049;
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    }
    .upload-box {
        border: 2px dashed #4CAF50;
        padding: 2rem;
        border-radius: 10px;
        text-align: center;
        background-color: #f8f9fa;
    }
    .stats-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .success-box {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    h1 {
        color: #2c3e50;
        text-align: center;
        padding: 1rem 0;
    }
    .highlight-table {
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    </style>
""", unsafe_allow_html=True)

# Header
st.title("🧪 โปรแกรมคำนวณค่าเฉลี่ย Final Conc.")
st.markdown("---")

# ใช้ session_state เก็บผลลัพธ์ระหว่างการกดปุ่ม
if "result" not in st.session_state:
    st.session_state.result = None
if "minus_result" not in st.session_state:
    st.session_state.minus_result = None
if "compounds" not in st.session_state:
    st.session_state.compounds = None
if "selected_compounds" not in st.session_state:
    st.session_state.selected_compounds = None

def safe_float_convert(value):
    """แปลงค่าเป็น float อย่างปลอดภัย"""
    if pd.isna(value) or value is None:
        return 0.0
    
    if isinstance(value, str):
        value = value.strip()
        if value == "" or value.lower() in ['nan', 'none', 'null']:
            return 0.0
    
    try:
        result = float(value)
        if np.isnan(result) or np.isinf(result):
            return 0.0
        return result
    except:
        return 0.0

# Sidebar สำหรับการอัปโหลดไฟล์และตั้งค่า
with st.sidebar:
    st.header("📁 อัปโหลดไฟล์")
    st.markdown("อัปโหลดไฟล์ Excel หรือ CSV ของคุณ")
    uploaded_file = st.file_uploader(
        "เลือกไฟล์",
        type=["xlsx", "xls", "csv"],
        help="รองรับไฟล์ .xlsx, .xls และ .csv"
    )

    st.markdown("---")
    st.header("ℹ️ คำแนะนำการใช้งาน")
    st.markdown("""
    **ขั้นตอนการใช้งาน:**
    1. อัปโหลดไฟล์ข้อมูล
    2. กดปุ่ม **Calculate** เพื่อคำนวณค่าเฉลี่ย
    3. กดปุ่ม **Minus** เพื่อลบค่า Background (BK)
    4. 🆕 **เลือกสาร** ที่ต้องการดู (ถ้าต้องการ)
    5. กดปุ่ม **Export Excel** เพื่อดาวน์โหลดผลลัพธ์

    **รูปแบบไฟล์:**
    - แถวแรก: ชื่อตัวอย่าง (Sample names)
    - คอลัมน์แรก: ชื่อสาร (Compounds)
    - ต้องมีตัวอย่าง "BK" สำหรับการลบค่า Background

    **ฟีเจอร์พิเศษ:**
    - 🔍 กรองดูเฉพาะสารที่สนใจ
    - 📊 Export ได้ทั้งทั้งหมดและเฉพาะที่เลือก
    """)

if uploaded_file is not None:
    # อ่านไฟล์โดยไม่ใช้ header เพราะ row แรกเป็น sample names
    file_extension = uploaded_file.name.split('.')[-1].lower()
    try:
        if file_extension == "csv":
            df = pd.read_csv(uploaded_file, header=None)
        else:
            df = pd.read_excel(uploaded_file, header=None)
    except Exception as e:
        st.error("Error reading file: " + str(e))
        st.stop()
    
    # แทนที่ NaN ด้วย 0 ทันที
    df = df.fillna(0)

    # แสดงข้อมูลในรูปแบบสวยงาม
    st.success(f"✅ อัปโหลดไฟล์สำเร็จ: {uploaded_file.name}")

    # แสดง Stats ในรูปแบบ columns
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""
        <div class='stats-box'>
            <h3>📊 จำนวนแถว</h3>
            <h2>{df.shape[0]}</h2>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class='stats-box'>
            <h3>📋 จำนวนคอลัมน์</h3>
            <h2>{df.shape[1]}</h2>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class='success-box'>
            <h3>📁 ไฟล์</h3>
            <h4>{uploaded_file.name}</h4>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # แสดงตัวอย่างข้อมูลในรูป DataFrame
    with st.expander("👁️ ดูตัวอย่างข้อมูล (5 แถวแรก)", expanded=False):
        preview_df = df.head(5)
        st.dataframe(preview_df, use_container_width=True)
    
    # ปุ่มคำนวณ
    st.markdown("### 🔬 ขั้นตอนที่ 1: คำนวณค่าเฉลี่ย")
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        calculate_btn = st.button("🧮 Calculate", use_container_width=True, type="primary")

    if calculate_btn:
        try:
            # ตรวจสอบขนาด DataFrame
            if df.shape[0] < 2 or df.shape[1] < 2:
                st.error("ข้อมูลไม่เพียงพอ ต้องมีอย่างน้อย 2 แถว 2 คอลัมน์")
                st.stop()
            
            # Row แรก มีชื่อ sample เริ่มจากคอลัมน์ที่ 1
            sample_names = []
            for j in range(1, df.shape[1]):
                name = str(df.iloc[0, j]).strip()
                if name in ['0', 'nan', 'NaN', 'None', '', '0.0']:
                    name = f"Sample_{j}"
                sample_names.append(name)
            
            # Column แรก ตั้งแต่ row 1 ลงมาเป็น compound
            compounds_list = []
            for i in range(1, df.shape[0]):
                name = str(df.iloc[i, 0]).strip()
                if name in ['0', 'nan', 'NaN', 'None', '', '0.0']:
                    name = f"Compound_{i}"
                compounds_list.append(name)
            
            st.session_state.compounds = compounds_list

            # แสดงข้อมูลที่พบในรูปแบบสวยงาม
            col1, col2 = st.columns(2)
            with col1:
                st.info(f"🧪 **พบ {len(compounds_list)} สาร**")
                with st.expander("ดูรายชื่อสาร"):
                    for i, compound in enumerate(compounds_list, 1):
                        st.write(f"{i}. {compound}")

            with col2:
                st.info(f"🔬 **พบ {len(sample_names)} ตัวอย่าง**")
                with st.expander("ดูรายชื่อตัวอย่าง"):
                    for i, sample in enumerate(sample_names, 1):
                        st.write(f"{i}. {sample}")

            # เตรียม dictionary เก็บค่า
            samples = {}
            for sample in sample_names:
                samples[sample] = {}
                for compound in compounds_list:
                    samples[sample][compound] = []

            # อ่านข้อมูลจากไฟล์
            for i in range(1, df.shape[0]):
                compound = compounds_list[i-1]
                for j in range(1, df.shape[1]):
                    sample = sample_names[j-1]
                    value = safe_float_convert(df.iloc[i, j])
                    samples[sample][compound].append(value)

            # คำนวณค่าเฉลี่ย
            result = {}
            for sample in sample_names:
                result[sample] = {}
                for compound in compounds_list:
                    values = samples[sample][compound]
                    if len(values) > 0:
                        avg = sum(values) / len(values)
                        if np.isnan(avg) or np.isinf(avg):
                            avg = 0.0
                    else:
                        avg = 0.0
                    result[sample][compound] = avg
            
            st.session_state.result = result

            # แสดงผลลัพธ์
            st.markdown("---")
            st.success("✅ คำนวณค่าเฉลี่ยสำเร็จ!")
            st.markdown("### 📊 ตารางค่าเฉลี่ย Final Conc.")

            # สร้าง HTML table ที่สวยงาม
            html_table = """
            <div class='highlight-table'>
            <table style='border-collapse: collapse; width: 100%; background-color: white;'>
            """

            # Header row
            html_table += "<thead><tr style='background-color: #4CAF50; color: white;'>"
            html_table += "<th style='border: 1px solid #ddd; padding: 12px; text-align: left;'>Compound</th>"
            for sample in sample_names:
                html_table += f"<th style='border: 1px solid #ddd; padding: 12px; text-align: center;'>{sample}</th>"
            html_table += "</tr></thead><tbody>"

            # Data rows
            for idx, compound in enumerate(compounds_list):
                bg_color = "#f2f2f2" if idx % 2 == 0 else "white"
                html_table += f"<tr style='background-color: {bg_color};'>"
                html_table += f"<td style='border: 1px solid #ddd; padding: 10px; font-weight: bold;'>{compound}</td>"
                for sample in sample_names:
                    value = result[sample][compound]
                    html_table += f"<td style='border: 1px solid #ddd; padding: 10px; text-align: center;'>{value:.3f}</td>"
                html_table += "</tr>"

            html_table += "</tbody></table></div>"
            st.markdown(html_table, unsafe_allow_html=True)
            
        except Exception as e:
            st.error(f"เกิดข้อผิดพลาดในการคำนวณ: {str(e)}")
            st.write("รายละเอียดข้อผิดพลาด:", str(e))
    
    # ปุ่ม Minus
    st.markdown("---")
    st.markdown("### ➖ ขั้นตอนที่ 2: ลบค่า Background (BK)")
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        minus_btn = st.button("➖ Minus (ลบค่า BK)", use_container_width=True, type="primary")

    if minus_btn:
        if st.session_state.result is None:
            st.error("กรุณาคำนวณค่าเฉลี่ยก่อน")
        else:
            try:
                result = st.session_state.result
                
                # ตรวจหา BK sample
                bk_sample = None
                for sample in result.keys():
                    if "BK" in str(sample).upper():
                        bk_sample = sample
                        break
                
                if bk_sample is None:
                    st.error("❌ ไม่พบตัวอย่าง BK ในข้อมูล")
                    st.info("ตัวอย่างที่พบ: " + ", ".join(list(result.keys())))
                else:
                    st.info(f"🎯 ใช้ **{bk_sample}** เป็น Background")

                    minus_result = {}
                    sample_names = [s for s in result.keys() if s != bk_sample]
                    compounds_list = list(result[bk_sample].keys())

                    # คำนวณ Sample - BK
                    for sample in sample_names:
                        minus_result[sample] = {}
                        for compound in compounds_list:
                            sample_value = safe_float_convert(result[sample][compound])
                            bk_value = safe_float_convert(result[bk_sample][compound])
                            minus_result[sample][compound] = sample_value - bk_value

                    st.session_state.minus_result = minus_result

                    st.success("✅ ลบค่า Background สำเร็จ!")
                    st.markdown("### 📊 ตารางผลลัพธ์หลัง Minus (Sample - BK)")
                    st.caption("⚠️ ค่าที่มากกว่า 0.2 จะแสดงด้วยสีเหลือง")

                    # สร้าง HTML table สำหรับ minus result
                    html_table = """
                    <div class='highlight-table'>
                    <table style='border-collapse: collapse; width: 100%; background-color: white;'>
                    """

                    # Header row
                    html_table += "<thead><tr style='background-color: #FF6B6B; color: white;'>"
                    html_table += "<th style='border: 1px solid #ddd; padding: 12px; text-align: left;'>Compound</th>"
                    for sample in sample_names:
                        html_table += f"<th style='border: 1px solid #ddd; padding: 12px; text-align: center;'>{sample}</th>"
                    html_table += "</tr></thead><tbody>"

                    # Data rows with highlighting
                    for idx, compound in enumerate(compounds_list):
                        base_bg_color = "#f2f2f2" if idx % 2 == 0 else "white"
                        html_table += f"<tr style='background-color: {base_bg_color};'>"
                        html_table += f"<td style='border: 1px solid #ddd; padding: 10px; font-weight: bold;'>{compound}</td>"
                        for sample in sample_names:
                            value = minus_result[sample][compound]
                            # Highlight values > 0.2
                            if value > 0.2:
                                bg_color = "background-color: #FFD700; font-weight: bold;"
                            else:
                                bg_color = ""
                            html_table += f"<td style='border: 1px solid #ddd; padding: 10px; text-align: center; {bg_color}'>{value:.3f}</td>"
                        html_table += "</tr>"

                    html_table += "</tbody></table></div>"
                    st.markdown(html_table, unsafe_allow_html=True)

            except Exception as e:
                st.error(f"เกิดข้อผิดพลาดในการคำนวณ Minus: {str(e)}")

    # ส่วนกรองข้อมูลสาร (Filter Compounds)
    if st.session_state.minus_result is not None:
        st.markdown("---")
        st.markdown("### 🔍 กรองข้อมูลเฉพาะสารที่ต้องการดู")

        # ดึงรายชื่อสารทั้งหมด
        result = st.session_state.result
        all_compounds = list(next(iter(result.values())).keys()) if result else []

        # Multiselect เพื่อเลือกสาร
        selected_compounds = st.multiselect(
            "🧪 เลือกสารที่ต้องการดู (สามารถเลือกได้หลายตัว)",
            options=all_compounds,
            default=all_compounds,  # เริ่มต้นเลือกทั้งหมด
            help="เลือกสารที่ต้องการดูในตารางและ export"
        )

        if selected_compounds:
            st.markdown(f"**เลือกแล้ว {len(selected_compounds)} สาร จากทั้งหมด {len(all_compounds)} สาร**")

            # แสดงตารางที่ถูก filter
            st.markdown("### 📊 ตารางผลลัพธ์ที่กรองแล้ว")

            minus_result = st.session_state.minus_result

            # ตรวจหา BK sample
            bk_sample = None
            for sample in result.keys():
                if "BK" in str(sample).upper():
                    bk_sample = sample
                    break

            sample_names = [s for s in result.keys() if s != bk_sample]

            # สร้าง HTML table สำหรับข้อมูลที่ filter แล้ว
            html_table = """
            <div class='highlight-table'>
            <table style='border-collapse: collapse; width: 100%; background-color: white;'>
            """

            # Header row
            html_table += "<thead><tr style='background-color: #9C27B0; color: white;'>"
            html_table += "<th style='border: 1px solid #ddd; padding: 12px; text-align: left;'>Compound</th>"
            for sample in sample_names:
                html_table += f"<th style='border: 1px solid #ddd; padding: 12px; text-align: center;'>{sample}</th>"
            html_table += "</tr></thead><tbody>"

            # Data rows - แสดงเฉพาะสารที่เลือก
            for idx, compound in enumerate(selected_compounds):
                bg_color = "#f2f2f2" if idx % 2 == 0 else "white"
                html_table += f"<tr style='background-color: {bg_color};'>"
                html_table += f"<td style='border: 1px solid #ddd; padding: 10px; font-weight: bold;'>{compound}</td>"
                for sample in sample_names:
                    value = minus_result[sample][compound]
                    # Highlight values > 0.2
                    if value > 0.2:
                        bg_color = "background-color: #FFD700; font-weight: bold;"
                    else:
                        bg_color = ""
                    html_table += f"<td style='border: 1px solid #ddd; padding: 10px; text-align: center; {bg_color}'>{value:.3f}</td>"
                html_table += "</tr>"

            html_table += "</tbody></table></div>"
            st.markdown(html_table, unsafe_allow_html=True)

            # เก็บ selected compounds ไว้ใน session state
            st.session_state.selected_compounds = selected_compounds
        else:
            st.warning("⚠️ กรุณาเลือกอย่างน้อย 1 สาร")
            st.session_state.selected_compounds = all_compounds

    # Export Excel section
    st.markdown("---")
    st.markdown("### 💾 ขั้นตอนที่ 3: ดาวน์โหลดผลลัพธ์")

    col1, col2 = st.columns([2, 1])
    with col1:
        output_filename = st.text_input(
            "📝 ตั้งชื่อไฟล์",
            value="result.xlsx",
            help="กรอกชื่อไฟล์ที่ต้องการ (ต้องลงท้ายด้วย .xlsx)"
        )
    with col2:
        export_all = st.checkbox("📦 Export ทั้งหมด", value=False, help="ติ๊กถ้าต้องการ export สารทั้งหมด")

    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        export_btn = st.button("💾 Export Excel", use_container_width=True, type="primary")

    if export_btn:
        if st.session_state.minus_result is None:
            st.error("กรุณาคำนวณ Minus ก่อน")
        else:
            try:
                # สร้าง DataFrame จากผลลัพธ์
                minus_df = pd.DataFrame(st.session_state.minus_result)
                minus_df = minus_df.fillna(0.0)

                # กรองเฉพาะสารที่เลือก (ถ้าไม่ติ๊ก export ทั้งหมด)
                if not export_all and hasattr(st.session_state, 'selected_compounds') and st.session_state.selected_compounds:
                    # กรองเฉพาะแถวที่เลือก
                    minus_df = minus_df.loc[st.session_state.selected_compounds]
                    st.info(f"📊 กำลัง Export {len(st.session_state.selected_compounds)} สารที่เลือก")
                else:
                    st.info(f"📦 กำลัง Export ทั้งหมด {len(minus_df)} สาร")

                # แปลงค่าทั้งหมดเป็น float
                for col in minus_df.columns:
                    minus_df[col] = minus_df[col].apply(safe_float_convert)

                output = io.BytesIO()
                with pd.ExcelWriter(output, engine="openpyxl") as writer:
                    minus_df.to_excel(writer, sheet_name="Result", index=True)
                processed_data = output.getvalue()

                st.success("✅ สร้างไฟล์ Excel สำเร็จ!")

                col1, col2, col3 = st.columns([1, 1, 1])
                with col2:
                    st.download_button(
                        label="⬇️ ดาวน์โหลดไฟล์",
                        data=processed_data,
                        file_name=output_filename,
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True
                    )
                
            except Exception as e:
                st.error(f"เกิดข้อผิดพลาดในการ Export: {str(e)}")

else:
    # แสดงข้อความเมื่อยังไม่มีไฟล์
    st.info("👈 กรุณาอัปโหลดไฟล์จากแถบด้านซ้ายเพื่อเริ่มต้นใช้งาน")

    # แสดงคำแนะนำในหน้าหลัก
    st.markdown("### 🎯 วิธีการใช้งาน")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div style='text-align: center; padding: 20px; background-color: #e3f2fd; border-radius: 10px;'>
            <h3>📤 ขั้นตอนที่ 1</h3>
            <p><b>อัปโหลดไฟล์</b></p>
            <p>เลือกไฟล์ Excel หรือ CSV ที่มีข้อมูลตัวอย่าง</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div style='text-align: center; padding: 20px; background-color: #f3e5f5; border-radius: 10px;'>
            <h3>🧮 ขั้นตอนที่ 2</h3>
            <p><b>คำนวณค่าเฉลี่ย</b></p>
            <p>กดปุ่ม Calculate และ Minus เพื่อลบค่า Background</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div style='text-align: center; padding: 20px; background-color: #e8f5e9; border-radius: 10px;'>
            <h3>💾 ขั้นตอนที่ 3</h3>
            <p><b>ดาวน์โหลด</b></p>
            <p>Export ผลลัพธ์เป็นไฟล์ Excel</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("### 📋 ตัวอย่างรูปแบบข้อมูล")
    st.markdown("""
    ไฟล์ Excel/CSV ควรมีรูปแบบดังนี้:
    - **แถวที่ 1**: ชื่อตัวอย่าง (Sample names) โดยเซลล์แรกเป็นช่องว่าง
    - **คอลัมน์แรก**: ชื่อสารเคมี (Compound names) เริ่มจากแถวที่ 2
    - **ข้อมูล**: ค่าความเข้มข้น (Concentration values)
    - **BK Sample**: ต้องมีตัวอย่างที่มีชื่อประกอบด้วย "BK" เพื่อใช้เป็น Background
    """)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; padding: 20px; color: #666;'>
    <p>🧪 <b>EPA Calculator</b> - โปรแกรมคำนวณค่าเฉลี่ย Final Concentration</p>
    <p>Developed with ❤️ using Streamlit</p>
</div>
""", unsafe_allow_html=True)