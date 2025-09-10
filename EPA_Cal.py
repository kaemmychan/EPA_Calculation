import streamlit as st
import pandas as pd
import io
import numpy as np

st.title("โปรแกรมคำนวณค่าเฉลี่ย Final Conc.")

# ใช้ session_state เก็บผลลัพธ์ระหว่างการกดปุ่ม
if "result" not in st.session_state:
    st.session_state.result = None
if "minus_result" not in st.session_state:
    st.session_state.minus_result = None
if "compounds" not in st.session_state:
    st.session_state.compounds = None

uploaded_file = st.file_uploader("อัปโหลดไฟล์ Excel/CSV", type=["xlsx", "xls", "csv"])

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
    
    st.write("ข้อมูลที่อัปโหลด:")
    st.dataframe(df)
    
    # เมื่อกดปุ่ม Calculate ให้คำนวณค่าเฉลี่ยของ Final Conc.
    if st.button("Calculate"):
        # Row แรก (index 0) มีชื่อ sample เริ่มจากคอลัมน์ที่ 1 (index 1)
        sample_names = df.iloc[0, 1:].tolist()
        # Column แรก (index 0) ตั้งแต่ row 1 ลงมาเป็น compound
        compounds_list = df.iloc[1:, 0].tolist()
        st.session_state.compounds = compounds_list

        # เตรียม dictionary เก็บค่า: { sample: { compound: [values] } }
        samples = {}
        for sample in sample_names:
            samples[sample] = {}
            for compound in compounds_list:
                samples[sample][compound] = []

        # อ่านข้อมูลจากไฟล์ โดยเริ่มจาก row ที่ 1 (index 1) ลงไป
        for i in range(1, df.shape[0]):
            compound = df.iloc[i, 0]
            for j in range(1, df.shape[1]):
                sample = df.iloc[0, j]
                value = df.iloc[i, j]
                # ถ้าเจอค่า None, NaN หรือช่องว่าง ให้เป็น 0 (แทนที่จะข้ามไป)
                if value is None or (isinstance(value, float) and pd.isna(value)) or (isinstance(value, str) and value.strip() == ""):
                    value = 0
                else:
                    try:
                        value = float(value)
                    except:
                        value = 0
                samples[sample][compound].append(value)

        # คำนวณค่าเฉลี่ย Final Conc. สำหรับแต่ละ compound ในแต่ละ sample
        result = {}
        for sample, compounds_dict in samples.items():
            result[sample] = {}
            for compound, values in compounds_dict.items():
                if len(values) > 0:
                    avg = sum(values) / len(values)
                else:
                    avg = 0  # เปลี่ยนจาก np.nan เป็น 0
                result[sample][compound] = avg
        st.session_state.result = result

        # แสดงตารางผลลัพธ์
        result_df = pd.DataFrame(result)
        st.write("ตารางค่าเฉลี่ย Final Conc.:")
        st.dataframe(result_df.style.format("{:.3f}"))
    
    # เมื่อกดปุ่ม Minus ให้ทำการหักลบค่า BK
    if st.button("Minus"):
        if st.session_state.result is None:
            st.error("กรุณาคำนวณค่าเฉลี่ยก่อน")
        elif "BK" not in st.session_state.result:
            st.error("ไม่พบตัวอย่าง BK ในข้อมูล")
        else:
            result = st.session_state.result
            minus_result = {}
            # สำหรับ sample ที่ไม่ใช่ BK ให้นำค่ามาหักลบด้วยค่าใน sample BK
            for sample in result:
                if sample == "BK":
                    continue
                minus_result[sample] = {}
                for compound in result[sample]:
                    bk_value = result["BK"][compound]
                    if bk_value is None or (isinstance(bk_value, float) and np.isnan(bk_value)):
                        bk_value = 0
                    minus_result[sample][compound] = result[sample][compound] - bk_value
            st.session_state.minus_result = minus_result
            minus_df = pd.DataFrame(minus_result)
            st.write("ตารางผลลัพธ์หลัง Minus (Sample - BK):")

            # สร้าง style function สำหรับ highlight ค่าที่มากกว่า 0.2
            def highlight_values(val):
                if isinstance(val, (int, float)) and val > 0.2:
                    return 'background-color: yellow'
                return ''

            # แสดงตารางพร้อม highlight
            styled_df = minus_df.style.format("{:.3f}").applymap(highlight_values)
            st.dataframe(styled_df)
    
    # ให้ผู้ใช้ตั้งชื่อไฟล์ output
    output_filename = st.text_input("ตั้งชื่อไฟล์ output (เช่น result.xlsx)", value="result.xlsx")
    # เมื่อกดปุ่ม Export Excel ให้ export ตาราง minus ผลลัพธ์ออกมาเป็นไฟล์ Excel
    if st.button("Export Excel"):
        if st.session_state.minus_result is None:
            st.error("กรุณาคำนวณ Minus ก่อน")
        else:
            minus_df = pd.DataFrame(st.session_state.minus_result)
            output = io.BytesIO()
            # ใช้ engine 'openpyxl'
            with pd.ExcelWriter(output, engine="openpyxl") as writer:
                minus_df.to_excel(writer, sheet_name="Result", index=True)
            processed_data = output.getvalue()
            st.download_button(
                label="ดาวน์โหลดไฟล์ Excel",
                data=processed_data,
                file_name=output_filename,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
