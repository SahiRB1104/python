from flask import  Flask, request, jsonify

app = Flask(__name__)

@app.route('/')
def home():
  return jsonify({
    "message":"Flask backend is running."
  })
  
#GET api
@app.route('/api/users',methods=['GET'])
def get_users():
  users:[
    {"id":1,"name":"sahil"},
    {"id":2,"name":"om"}
  ]
  return jsonify(users)

#POST api
@app.route('/api/users',methods=['POST'])
def create_users():
  data-request.get_json()
  
  return jsonify({
    "message":"User Created.",
    "user": data
    
  }),201
  
  
if __name__ =='__main__':
  app.run(debug=True)

