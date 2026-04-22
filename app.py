from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from pyspark.sql import SparkSession
from pyspark.ml.classification import GBTClassificationModel
from pyspark.ml.feature import VectorAssembler
import pyspark.sql.functions as F

app = FastAPI(title="MLOps Ecommerce API")

# Initialize Spark once globally to save resources
spark = SparkSession.builder \
    .appName("Inference") \
    .config("spark.ui.enabled", "false") \
    .config("spark.driver.bindAddress", "127.0.0.1") \
    .getOrCreate()

# Load model - ensured path matches your folder structure
try:
    model = GBTClassificationModel.load("model")
except Exception as e:
    print(f"Error loading model: {e}")

class UserSession(BaseModel):
    total_events: float
    views: float
    add_to_cart: float
    unique_items: float
    session_duration: float
    event_rate: float

@app.post("/predict")
def predict(data: UserSession):
    try:
        # Convert input to Spark DataFrame
        input_df = spark.createDataFrame([data.dict()])
        
        # Assemble features (Matches your notebook's logic) [cite: 11]
        assembler = VectorAssembler(
            inputCols=["total_events", "views", "add_to_cart", "unique_items", "session_duration", "event_rate"],
            outputCol="features"
        )
        final_data = assembler.transform(input_df)
        
        # Inference
        prediction = model.transform(final_data)
        
        # Extract probability of purchase (class 1)
        prob_vec = prediction.select("probability").collect()[0][0]
        prob_value = float(prob_vec[1]) 

        # Your specific discount logic from the notebook [cite: 11]
        discount = 1 if 0.05 < prob_value < 0.25 else 0
        
        return {
            "purchase_probability": round(prob_value, 4),
            "suggest_discount": discount
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
def home():
    return {"status": "online", "model": "GBTClassifier_v1"}