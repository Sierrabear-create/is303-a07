1. Dataset Description. What data did you collect? From where? How many records? What are the columns/fields?
I collected the authors, quotes per author and tag frequency from "https://quotes.toscrape.com/. I collected three pages worth, finding the quote through class_text, the author through class_author, and the tags through class_tags. 
The columns and fields include what was listed in class Quote(Model) as: author, quote_body, and tags.

2. Pipeline Description. Walk through each step of your pipeline: what does each function do? How do the pieces connect?

First, I imported peewee, SQLiteDatabase, pandas, BeautifulSoup, and the matplotlib. 
Next, I made Class Quote to hold the data about the columns and what kind of data they would hold. (Integer, Text, etc.) I also made Class Meta to let Python know where to store the database.
Then, I fetched the data using the function def fetch():, first looking for errors and printing a response if there is one, then if it worked, using BeautifulSoup to call the html to parse it. 

The next function was scraped_quotes():, where I scraped the quotes using time.sleep(1) to be a (good digital citizen), made the maximum number of pages to scrape three, made a list and appended the results to that list. I parsed the html by looking for the quotes, authors, and tags in their respective classes and stripped the html to only get the text I needed. I made sure to increase the page numbers outside the loop and return the data once all three pages were collected. 

After that, I stored the data by first checking for empty records, then used db.atomic() to add all the records at once. (I learned by asking AI for better methods to store the data safely. Apparently, it prevents duplicates if your program crashes mid-run!) the on._conflict_ignore() is meant to ensure that no duplicates enter the database, and if python's panicked, it doesn't throw an error but kicks it out anyways.

The next function def analyze(): was meant to analyze the data and query the database. It grouped by author and sorted ascending = False for the total quote count. It printed the results and returned the dataframe. 
 
The second to last function was the def visualize(): one, which made the matplotlib into a graph, following the same grouping and ascension that the previous function did. This function was probably the easiest one to make. (I like visuals.)

Last, the main() function, which was the function that held the database connection and table creation and all the prep work, including pulling the scraped_data list where the data would be stored in the scrape quotes function. It ran the other data functions, closed the database and printed an end result. 

After the main() function was defined, it was called upon at the very bottom. 


3. Findings. What did your analysis reveal? Reference your groupby results and chart. What was surprising or interesting?

I was surprised to find that when counting the number of quotes per author, there was no easy or predictable pattern. Albert Einstein had the most, so I assumed there would be other authors from history that were quoted more highly as well, but the one with the second-most was J.K. Rowling, so there was no correlation there. None alphabetically correlated either. 

4. Ethical Considerations. How did you ensure your data collection was ethical? Did you check robots.txt? Did you use rate limiting? Are there any concerns about the data you collected?

I did not check robots.txt (I forgot) but I did add time.sleep(1) to ensure the page loaded properly for others who may have been on it. 

5. Limitations. What are the limits of your analysis? What would you do differently with more time?
I didn't have much data to work with, but I would've tried to find more mentions of their biography or places of origin to see if there was a correlation between quotes of one tag (like love or humour) in one century compared to another. 