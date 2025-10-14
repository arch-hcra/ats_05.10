from flask import Flask

app = Flask(__name__)

@app.route('/')
def home():
    return "Hello test app my new CI/CD"


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=7823, debug=True)
