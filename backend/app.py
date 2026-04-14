from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import pandas as pd
import io
import os
from analyzer import ModelAnalyzer
from documentor import ReportGenerator

app = Flask(__name__)
CORS(app)

REPORTS_DIR = os.path.join(os.getcwd(), "reports")
if not os.path.exists(REPORTS_DIR):
    os.makedirs(REPORTS_DIR)

@app.route("/", methods=["GET"])
def root():
    return jsonify({"message": "Model Analyzer and Documentor Flask API is running."})

@app.route("/api/analyze", methods=["POST"])
def analyze_data():
    try:
      
        if 'file' not in request.files:
            return jsonify({"status": "error", "message": "No file part"}), 400
        
        file = request.files['file']
        domain = request.form.get('domain')
        report_format = request.form.get('format')

        if not file or not domain or not report_format:
            return jsonify({"status": "error", "message": "Missing file, domain, or format"}), 400

        filename = file.filename
        if filename.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(file.read()))
        elif filename.endswith(".xlsx"):
            df = pd.read_excel(io.BytesIO(file.read()))
        else:
            return jsonify({"status": "error", "message": "Unsupported file format"}), 400

        analyzer = ModelAnalyzer(df, domain)
        results = analyzer.run_analysis()

        generator = ReportGenerator(results, domain, report_format)
        report_path = generator.generate_report()
 
        report_filename = os.path.basename(report_path)
        
        return jsonify({
            "status": "success",
            "results": results,
            "report_filename": report_filename
        })

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/api/download/<filename>", methods=["GET"])
def download_report(filename):

    return send_from_directory(REPORTS_DIR, filename, as_attachment=True)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
