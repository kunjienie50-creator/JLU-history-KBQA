from flask import Flask, request, jsonify, render_template
from main_process import qa_pipeline

app = Flask(__name__)


@app.route('/')
def index():
    return render_template('index3.html')  # 返回网页


@app.route('/qa', methods=['GET'])
def qa_service():
    question = request.args.get('question')
    if not question:
        return jsonify({"error": "请提供问题参数question"}), 400

    try:
        answer = qa_pipeline(question)
        return jsonify({"question": question, "answer": answer})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)
