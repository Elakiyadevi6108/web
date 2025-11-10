from flask_login import UserMixin

class User(UserMixin):
    def __init__(self, id, email, name=None, locale='en'):
        self.id = id
        self.email = email
        self.name = name
        self.locale = locale

    @staticmethod
    def from_dict(d):
        return User(id=d['_id'], email=d['email'], name=d.get('name'), locale=d.get('locale','en'))
