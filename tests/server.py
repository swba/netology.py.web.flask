from environs import env
env.read_env()

from app import app
app.run(debug=True)
