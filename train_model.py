
import os
import pickle

from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline


# Training examples for our expense categories

descriptions = [
    # Food
    "pizza burger restaurant food",
    "dominos pizza lunch dinner",
    "apple banana mango fruits",
    "vegetables fruits milk grocery",
    "swiggy zomato food order",
    "restaurant cafe breakfast lunch",
    "ice cream cake sweets",
    "bread rice flour grocery",

    # Travel
    "uber ola taxi cab auto",
    "bus train metro petrol fuel",
    "flight railway ticket travel",
    "cab ride transport journey",
    "hotel booking trip travel",

    # Shopping
    "amazon shopping clothes shoes",
    "flipkart mobile electronics shopping",
    "shopping mall purchase",
    "apple iphone macbook electronics",
    "laptop computer mobile purchase",
    "shirt jeans shoes shopping",

    # Education
    "college books stationery",
    "school fees tuition course",
    "university education exam fees",
    "notebook pen pencil books",
    "online course learning",

    # Bills
    "electricity water internet bill",
    "mobile recharge phone bill",
    "wifi broadband utility bill",
    "gas cylinder bill payment",
    "telephone monthly bill",

    # Healthcare
    "doctor hospital medicine",
    "medical pharmacy health",
    "clinic appointment medicine",
    "medical test health checkup",

    # Entertainment
    "movie cinema entertainment",
    "netflix subscription games",
    "concert music entertainment",
    "video game subscription"
]

categories = [
    "Food", "Food", "Food", "Food",
    "Food", "Food", "Food", "Food",

    "Travel", "Travel", "Travel", "Travel", "Travel",

    "Shopping", "Shopping", "Shopping", "Shopping",
    "Shopping", "Shopping",

    "Education", "Education", "Education", "Education", "Education",

    "Bills", "Bills", "Bills", "Bills", "Bills",

    "Healthcare", "Healthcare", "Healthcare", "Healthcare",

    "Entertainment", "Entertainment", "Entertainment", "Entertainment"
]



# Create machine learning pipeline
model = Pipeline([
    ("vectorizer", CountVectorizer()),
    ("classifier", MultinomialNB())
])


# Train the model
model.fit(descriptions, categories)


# Save trained model
os.makedirs("ml_model", exist_ok=True)

with open("ml_model/expense_model.pkl", "wb") as file:
    pickle.dump(model, file)


print("SmartSpend AI model trained successfully!")

# Test predictions
test_data = [
    "Dominos Pizza",
    "Uber Ride",
    "Amazon Shopping",
    "College Books"
]

print("\nTesting model:")

for item in test_data:
    prediction = model.predict([item])[0]
    print(item, "->", prediction)
