import streamlit as st
import requests
from PIL import Image
import io

# Page Settings
st.set_page_config(page_title="IdentityGuard AI - KYC", layout="wide")

st.title("🛡️ IdentityGuard AI  ")
st.markdown("Graduation Project Live Demo Presentation")
st.write("---")

# Yan yana iki kolon oluştur (Dosya Yükleme Alanları)
col1, col2 = st.columns(2)

with col1:
    st.subheader("📸 ID Document Front Side")
    front_file = st.file_uploader("Select front side image...", type=["jpg", "jpeg", "png"], key="front")
    if front_file:
        st.image(front_file, caption="Uploaded Front Side", use_column_width=True)

with col2:
    st.subheader("📸 ID Document Back Side")
    back_file = st.file_uploader("Select back side image...", type=["jpg", "jpeg", "png"], key="back")
    if back_file:
        st.image(back_file, caption="Uploaded Back Side", use_column_width=True)

st.write("---")


if st.button(" ANALYZE AND VERIFY IDENTITY", use_container_width=True):
    if front_file and back_file:
        with st.spinner(" Please wait..."):
            try:
                
                files = {
                    "front_file": (front_file.name, front_file.getvalue(), front_file.type),
                    "back_file": (back_file.name, back_file.getvalue(), back_file.type)
                }
                
                
                response = requests.post("http://127.0.0.1:8000/v1/validate-identity", files=files)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    if data.get("success"):
                        
                        approval = data.get("system_approval", False)
                        if approval:
                            st.success("##  ✅ SYSTEM APPROVAL GRANTED: IDENTITY VERIFIED")
                        else:
                            st.error("## ❌ SYSTEM APPROVAL DENIED: SUSPICIOUS / INVALID DOCUMENT")
                        
                        st.write("---")
                        
                        
                        res_col1, res_col2 = st.columns(2)
                        
                        with res_col1:
                            st.markdown("### 🔒 Security and Fraud Report")
                            report = data.get("security_report", {})
                            
                            st.write(f"**Front Side Texture Analysis (AI):** {'🟢 AUTHENTIC' if report.get('is_front_authentic') else '🔴 SUSPICIOUS'}")
                            st.write(f"**Back Side Texture Analysis (AI):** {'🟢 AUTHENTIC' if report.get('is_back_authentic') else '🔴 SUSPICIOUS'}")
                        
                        with res_col2:
                            st.markdown("### 📋 Extracted ID Information via OCR")
                            extracted = data.get("extracted_data", {})
                            
                            st.info(f"**T.C. Identity Number (Front):** {extracted.get('tc_no')}")
                            st.info(f"**T.C. Identity Number (MRZ):** {extracted.get('mrz_tc_no')}")
                            st.info(f"**First Name:** {extracted.get('name')}")
                            st.info(f"**Last Name:** {extracted.get('surname')}")
                            
                        
                        with st.expander("🔍 View Raw MRZ Lines"):
                            for line in extracted.get("raw_mrz_lines", []):
                                st.code(line)
                    else:
                        st.error(f"Backend Error: {data.get('error')}")
            except Exception as e:
                st.error(f"Server Connection  Error. Details: {e}")
    else:
       
        st.warning("⚠️ Please upload both front and back side photos of the ID document!")