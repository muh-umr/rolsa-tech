import tkinter as tk
from tkinter import messagebox
import datetime

def analyse_text():
    text= text_input.get("1.0",tk.END).strip()
    word_count=len(text.split())
    char_count=len(text)
    
    word_count_var.set(str(word_count))
    char_count_var.set(str(char_count))
    
    
    with open("user_test_log.txt", "a") as log:
        log.write(f"[{datetime.datetime.now()}] input: {text}\n")


def submit_feedback():
    ease=ease_input.get()
    suggestion = suggestion_input.get("1.0",tk.END).strip()
    
    if not ease or not ease.isdigit() or int(ease) not in range(1,6):
        messagebox.showerror("Invalid input", "please enter a rate between 1-5")
        
        return
    
    feedback={
        "timestamp": str(datetime.datetime.now()), 
        "ease_of_use": ease,
        "suggestions": suggestion
    
        }
    
    with open("use_feedback.txt", "a") as file:
        file.write(str(feedback) + "\n")
        
    messagebox.showinfo("Feedback received")
    ease_input.delete(0, tk.END)
    suggestion_input.delete("1.0", tk.END)
    
# create main windows

root =tk.Tk()
root.title("text analyser ! ")
root.geometry("500x500")

tk.Label(root, text= "Enter your text here: ").pack()
text_input=tk.Text(root, height=5, width=40)
text_input.pack(pady=5)


tk.Button(root, text="Analyse text", command=analyse_text).pack(pady=5)


# output section of the anlayser
word_count_var = tk.StringVar()
char_count_var = tk.StringVar()

tk.Label(root, text="word count: ").pack()
tk.Label(root, textvariable=word_count_var).pack()

tk.Label(root, text="character count: ").pack()
tk.Label(root, textvariable=char_count_var).pack()


# feedback holder
tk.Label(root, text="\n---Feedback---").pack()



tk.Label(root, text="Ease of use (1-5): ").pack()
ease_input=tk.Entry(root)
ease_input.pack()


tk.Label(root, text="Suggesstions please: ").pack()
suggestion_input= tk.Text(root, height=3, width=50)
suggestion_input.pack()

tk.Button(root, text="Submit feedback", command=submit_feedback).pack(pady=10)


root.mainloop()