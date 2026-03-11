from mangum import Mangum

from src.config import Config
from src.api.main import app

Config.validate()
handler = Mangum(app, lifespan="off")
