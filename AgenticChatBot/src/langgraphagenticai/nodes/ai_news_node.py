from tavily import TavilyClient
from langchain_core.prompts import ChatPromptTemplate


class AINewsNode : 
    def __init__(self, llm, tavily_api_key):
        """
        Initialize AI News Node with API key for Tavily and GROQ
        """
        self.tavily_api_key = tavily_api_key
        self.tavily = TavilyClient(api_key=self.tavily_api_key)
        self.llm = llm
        self.state={}

    def fetch_news(self, state:dict)->dict:
        """
        Fetch AI news based on frequency(daily, monthly, weekly)
        Args : State dictionary containing frequency 
        Return : dict : Updated state with news_data key containing ai news
        """
        try : 
            first_message = state['messages'][0]

            # Handle both string and LangChain message object
            if isinstance(first_message, str):
                frequency = first_message.lower()
            else:
                frequency = first_message.content.lower()
            self.state['frequency'] = frequency
            time_range_map = {'daily' : 'd', 'weekly':'w', 'monthly':'m', 'yearly':'y'}
            days_map = {'daily':1, 'weekly':7, 'monthly':30, 'yearly':366}

            response = self.tavily.search(
                query="Top Artificial Intelligence (AI) technology news India and globally",
                topic="news",
                time_range=time_range_map[frequency],
                include_answer="advanced",
                max_results=15,
                days=days_map[frequency],
                # include_domains=["techcrunch.com", "venturebeat.com/ai", .. ] # Uncomment and add domains if needed
            )

            state['news_data'] = response.get('results', [])
            self.state['news_data'] = state['news_data']
        except Exception as e :
            raise ValueError(f"fetch_news error {e}")

        return state

    def summarize_news(self, state:dict) -> dict:
        """
        Summarize fetched news using LLM
        Args : State dict containing the news data
        Returns : dict - updated State dict with summarized news data

        """
        news_items = self.state['news_data']

        prompt_template = ChatPromptTemplate.from_messages([
        ("system", """Summarize AI news articles into markdown format. For each item include:
        - Date in ** YYYY-MM-DD ** format in IST timezone
        - Concise sentences summary from latest news
        - Sort news by date wise (latest first)
        - Source URL as link
        Use format:
        ### [Date]
        - [Summary] (URL)"""),
        ("user", "Articles: \n{articles}")

        ])

        articles_str = "\n\n". join([
        f"Content: {item.get('content','')}nURL: {item.get('url','')}\nDate: {item.get('published_date', '')}"
        for item in news_items])

        response = self.llm.invoke(prompt_template.format(articles=articles_str))
        state['summary'] = response.content
        self.state['summary'] = state['summary']
        return self.state

    def save_result(self, state:dict)->dict:
        frequency = self.state['frequency']
        summary = self.state['summary']
        filename = f"./AINews/{frequency}_summary.md"
        with open(filename, 'w') as f:
            f.write(f"#{frequency.capitalize()} AI News Summary \n\n")
            f.write(summary)
        self.state['filename'] = filename
        return self.state