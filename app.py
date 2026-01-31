import streamlit as st
import ocrmypdf
import os
from PIL import Image
import img2pdf
import shutil

# 임시 폴더 설정
UPLOAD_DIR = "temp_uploads"
OUTPUT_DIR = "temp_outputs"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

st.title("📚 Book to Searchable PDF")
st.write("책 사진을 업로드하면 텍스트 검색이 가능한 PDF로 변환합니다.")

# 1. 파일 업로드 (여러 장 가능)
uploaded_files = st.file_uploader("사진을 순서대로 선택하세요", type=["jpg", "png", "jpeg"], accept_multiple_files=True)

if uploaded_files:
    if st.button("PDF 변환 시작"):
        progress_bar = st.progress(0)
        st.info("변환 중입니다. 사진이 많으면 시간이 걸릴 수 있습니다...")
        
        image_paths = []
        
        # 2. 이미지 전처리 (용량 최적화)
        for i, uploaded_file in enumerate(uploaded_files):
            # 이미지 열기
            img = Image.open(uploaded_file)
            
            # 원본 해상도(가로/세로)는 유지하되, JPEG 품질을 70%로 낮춰 용량 최소화
            save_path = os.path.join(UPLOAD_DIR, f"page_{i}.jpg")
            img.save(save_path, "JPEG", quality=70, optimize=True)
            image_paths.append(save_path)
        
        progress_bar.progress(30)
        
        # 3. 이미지를 1차 PDF로 병합 (img2pdf 사용 - 원본 비율 완벽 유지)
        temp_pdf_path = os.path.join(UPLOAD_DIR, "merged_temp.pdf")
        with open(temp_pdf_path, "wb") as f:
            f.write(img2pdf.convert(image_paths))
            
        progress_bar.progress(50)
        
        # 4. OCR 처리 및 최종 최적화 (OCRmyPDF 사용)
        output_pdf_path = os.path.join(OUTPUT_DIR, "final_ocr_book.pdf")
        
        try:
            # ocrmypdf 실행
            # -l kor+eng: 한국어, 영어 동시 인식
            # --optimize 1: 안전한 수준의 용량 최적화
            # --force-ocr: 이미지가 있어도 강제로 텍스트 인식 시도
            ocrmypdf.ocr(
                input_file=temp_pdf_path,
                output_file=output_pdf_path,
                language=["kor", "eng"],
                optimize=1,
                deskew=True,  # 기울어진 사진 자동 보정
                force_ocr=True
            )
            progress_bar.progress(100)
            st.success("변환 완료! 아래 버튼을 눌러 다운로드하세요.")
            
            # 5. 다운로드 버튼 제공
            with open(output_pdf_path, "rb") as f:
                st.download_button(
                    label="📥 PDF 다운로드",
                    data=f,
                    file_name="my_book_scan.pdf",
                    mime="application/pdf"
                )
                
        except Exception as e:
            st.error(f"오류가 발생했습니다: {e}")
            
        # 청소 (임시 파일 삭제)
        # 실사용 시에는 바로 지우지 않거나 주기적으로 지우는 로직 추가 필요