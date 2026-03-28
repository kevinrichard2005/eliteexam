from flask import Flask, render_template
from config import Config
from extensions import db, login_manager, migrate
from models import User, Result

def create_app(config_class=Config):
    # Set root as template and static folder
    app = Flask(__name__, template_folder='.', static_folder='.')
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)

    login_manager.login_view = 'auth.login'

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # Import blueprints from root files
    from auth import auth_bp
    from dashboard import dashboard_bp
    from course import course_bp
    from exam import exam_bp
    from taking import taking_bp
    from result import result_bp
    from analytics import analytics_bp
    from profile import profile_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
    app.register_blueprint(course_bp, url_prefix='/course')
    app.register_blueprint(exam_bp, url_prefix='/exam')
    app.register_blueprint(taking_bp, url_prefix='/taking')
    app.register_blueprint(result_bp, url_prefix='/result')
    app.register_blueprint(analytics_bp, url_prefix='/analytics')
    app.register_blueprint(profile_bp, url_prefix='/profile')

    @app.route('/')
    def index():
        exams_done = db.session.query(Result).count()
        return render_template('index.html', exams_done=exams_done)

    return app

app = create_app()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
