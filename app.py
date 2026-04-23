from flask import Flask
from flask_restx import Api, Resource, fields
from flask_sqlalchemy import SQLAlchemy
from config import DATABASE_URI

app = Flask(__name__)

# Database config
app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URI
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Swagger API
api = Api(app,
          title="User CRUD API",
          version="1.0",
          description="Flask CRUD with PostgreSQL")

ns = api.namespace('users', description="User operations")

# Database Model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100))


# Swagger Model
user_model = api.model('User', {
    'name': fields.String(required=True),
    'email': fields.String(required=True)
})


# CREATE
@ns.route('/')
class CreateUser(Resource):

    @ns.expect(user_model)
    def post(self):

        data = api.payload

        new_user = User(
            name=data['name'],
            email=data['email']
        )

        db.session.add(new_user)
        db.session.commit()

        return {"message": "User created"}


# READ
@ns.route('/all')
class GetUsers(Resource):

    def get(self):

        users = User.query.all()

        result = []

        for u in users:
            result.append({
                "id": u.id,
                "name": u.name,
                "email": u.email
            })

        return result


# UPDATE
@ns.route('/<int:id>')
class UpdateUser(Resource):

    @ns.expect(user_model)
    def put(self, id):

        user = User.query.get(id)

        if not user:
            return {"message": "User not found"}

        data = api.payload

        user.name = data['name']
        user.email = data['email']

        db.session.commit()

        return {"message": "User updated"}


# DELETE
@ns.route('/delete/<int:id>')
class DeleteUser(Resource):

    def delete(self, id):

        user = User.query.get(id)

        if not user:
            return {"message": "User not found"}

        db.session.delete(user)
        db.session.commit()

        return {"message": "User deleted"}


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)