import ast
import re
import matplotlib.pyplot as plt
from collections import Counter


def load_feedback(file_path="use_feedback.txt"):
    feedback_data=[]
    
    with open(file_path, "r") as file:
        for line in file:
            try:
                feedback=ast.literal_eval(line.strip())
                feedback_data.append(feedback)
            except Exception as e:
                print(f"Error parsing line: {line} - {e}")
    return feedback_data


# analyse the rating and suggestion
def anlayse_feedback(feedback_data): 
    ease_ratings = []
    suggestions_text = ""
    for feedback in feedback_data: 
        if 'ease_of_use' in feedback:
            ease_ratings.append(int(feedback['ease_of_use']))
        if 'suggestions' in feedback:
            suggestions_text+= " " + feedback['suggestions'].lower()
            
            
    return ease_ratings, suggestions_text



# plot
def plot_ease_of_use(ratings):
    rating_counts = Counter(ratings)
    ratings_sorted = sorted(rating_counts.items())
    
    x = [str (r[0]) for r in ratings_sorted]
    y = [r[1] for r in ratings_sorted]
    
    plt.figure(figsize= (6,4))
    plt.bar(x,y,color='skyblue')
    plt.xlabel('Ease of use rating (1-5)')
    plt.ylabel('Number of users')
    plt.title("EASE OF USE RATINGS")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.show()
    
    
    
    
    
# plot most common used word by users.
def plot_common_suggestion_word(suggestions_text, top_n = 10):
    words=re.findall(r'\b\w+\b', suggestions_text)
    stop_words= {'the', 'and', 'is', 'to', 'of', 'this', 'that', 'for' , 'in', 'on', 'you', 'i', 'a'}
    filtered_words = [word for word in words if word not in stop_words]
    word_counts = Counter(filtered_words).most_common(top_n)
    x =[wc[0] for wc in word_counts]
    y =[wc[1] for wc in word_counts]
    
    plt.figure(figsize= (8,4))
    plt.bar(x,y,color='blue')
    plt.xlabel('Frequency')
    plt.ylabel('')
    plt.title(f"TOP {top_n} WORDS")
    plt.gca().invert_yaxis()
    plt.tight_layout()
    plt.show()
    
    
    
if __name__ == "__main__":
    feedback=load_feedback()
    if not feedback:
        print("Not enough data available")
    else:
        ease_ratigns, suggestions_text = anlayse_feedback(feedback)
        plot_ease_of_use(ease_ratigns)
        plot_common_suggestion_word(suggestions_text)