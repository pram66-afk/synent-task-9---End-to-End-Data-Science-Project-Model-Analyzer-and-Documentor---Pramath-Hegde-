import os
import google.generativeai as genai
from fpdf import FPDF
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

class ReportGenerator:
    def __init__(self, analysis_results, domain, format_type):
        self.results = analysis_results
        self.domain = domain
        self.format_type = format_type
        self.report_dir = "reports"
        
        if not os.path.exists(self.report_dir):
            os.makedirs(self.report_dir)

    def generate_ai_content(self, section_name):
        """Uses Gemini to generate academic prose for the report"""
        try:
            model = genai.GenerativeModel('gemini-1.5-flash')
            best_model = self.results.get('best_fit_model', {})
            prompt = f"""
            Write a formal academic {section_name} for a research paper in the {self.domain} domain.
            The paper uses machine learning to analyze data.
            Key findings: The best model was {best_model.get('model_name')} with an R2 score of {best_model.get('R2')}.
            Format: Professional, academic, and technical. 
            Limit to 150 words.
            """
            response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"This research explores the application of machine learning in {self.domain}. " \
                   f"The results demonstrate that {self.results['best_fit_model']['model_name']} provides " \
                   f"robust predictive performance for the analyzed dataset."

    def generate_report(self):
        report_name = f"analysis_report_{self.domain.lower()}_{self.format_type.lower()}.pdf"
        report_path = os.path.join(self.report_dir, report_name)
        
        # Initialize FPDF
        pdf = FPDF()
        pdf.add_page()
        
        # 1. Header (Title & Authors)
        pdf.set_font("Times", "B", 20)
        pdf.cell(0, 10, f"Automated {self.domain} Intelligence Report", ln=True, align="C")
        pdf.set_font("Times", "I", 12)
        pdf.cell(0, 10, f"Format Style: {self.format_type} Standard", ln=True, align="C")
        pdf.cell(0, 10, f"Model Analyzer System with AI Collaboration", ln=True, align="C")
        pdf.cell(0, 10, f"Date: {datetime.now().strftime('%Y-%m-%d')}", ln=True, align="C")
        pdf.ln(10)

        # 2. Abstract (AI Generated)
        pdf.set_font("Times", "B", 14)
        pdf.cell(0, 10, "I. ABSTRACT", ln=True)
        pdf.set_font("Times", "", 11)
        abstract = self.generate_ai_content("Abstract")
        pdf.multi_cell(0, 6, abstract)
        pdf.ln(5)

        # 3. Methodology
        pdf.set_font("Times", "B", 14)
        pdf.cell(0, 10, "II. EXPERIMENTAL METHODOLOGY", ln=True)
        pdf.set_font("Times", "", 11)
        pdf.multi_cell(0, 6, f"The investigation utilized a dataset comprising {self.results['eda']['n_rows']} instances "
                             f"and {self.results['eda']['n_cols']} features. Automated preprocessing "
                             f"involved missing value imputation, categorical encoding, and feature scaling. "
                             f"A total of {len(self.results['models'])} machine learning models were evaluated "
                             f"using a standard 80/20 train-test split configuration.")
        pdf.ln(5)

        # 4. Results (The Best Model Table)
        pdf.set_font("Times", "B", 14)
        pdf.cell(0, 10, "III. PERFORMANCE ANALYSIS RESULTS", ln=True)
        pdf.set_font("Times", "B", 11)
        
        # Table Header
        pdf.cell(60, 10, "Model Name", border=1, align="C")
        pdf.cell(40, 10, "R2 Score", border=1, align="C")
        pdf.cell(40, 10, "MAE", border=1, align="C")
        pdf.cell(40, 10, "MARD", border=1, align="C")
        pdf.ln()
        
        # Table Content
        pdf.set_font("Times", "", 11)
        best = self.results['best_fit_model']
        pdf.cell(60, 10, best['model_name'], border=1)
        pdf.cell(40, 10, str(best['R2']), border=1, align="C")
        pdf.cell(40, 10, str(best['MAE']), border=1, align="C")
        pdf.cell(40, 10, str(best['MARD']), border=1, align="C")
        pdf.ln(15)

        # 5. Suggested Models (Runner-ups)
        pdf.set_font("Times", "B", 14)
        pdf.cell(0, 10, "IV. MODEL RANKING & SUGGESTIONS", ln=True)
        pdf.set_font("Times", "", 11)
        pdf.multi_cell(0, 6, "Beyond the primary recommendation, the following algorithms demonstrated competitive alternative performance metrics:")
        pdf.ln(2)
        
        for m in self.results.get('runner_ups', []):
            pdf.cell(0, 8, f"- {m['model_name']}: R2 Score = {m['R2']}, MAE = {m['MAE']}", ln=True)
        pdf.ln(10)

        # 6. Conclusion (AI Generated)
        pdf.set_font("Times", "B", 14)
        pdf.cell(0, 10, "V. CONCLUSION", ln=True)
        pdf.set_font("Times", "", 11)
        conclusion = self.generate_ai_content("Conclusion")
        pdf.multi_cell(0, 6, conclusion)

        # Finalize
        pdf.output(report_path)
        return report_path
