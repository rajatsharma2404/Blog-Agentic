import streamlit as st
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
import json

class DisplayResultStreamlit:
    def __init__(self, usecase, graph, user_message):
        self.usecase=usecase
        self.graph=graph
        self.user_message=user_message

    def display_result_on_ui(self):

        if self.usecase == "Basic Chatbot":

            with st.chat_message("user"):
                st.write(self.user_message)

            for event in self.graph.stream({
                "messages": [HumanMessage(content=self.user_message)]
            }):

                for value in event.values():

                    if "messages" in value:
                        ai_reply = value["messages"][-1].content

                        with st.chat_message("assistant"):
                            st.write(ai_reply)

        elif self.usecase == "Chatbot with Web":

            with st.chat_message("user"):
                st.write(self.user_message)

            initial_state = {
                "messages": [HumanMessage(content=self.user_message)]
            }

            res = self.graph.invoke(initial_state)

            for message in res["messages"]:
                
                # Tool Message code for developer tools
                # if isinstance(message, ToolMessage):
                #     with st.chat_message("assistant"):
                #         st.write("🔧 Tool used:")
                #         st.write(message.content)

                if isinstance(message, AIMessage) and message.content:
                    with st.chat_message("assistant"):
                        st.write(message.content)


        elif self.usecase == "AI News":
            frequency = self.user_message
            with st.spinner("Fetching and summarizing news ... I"):
                result = self.graph.invoke({"messages": [HumanMessage(content=frequency.lower())]})
                try:
                # Read the markdown file
                    AI_NEWS_PATH = f"./AINews/{frequency.lower() }_summary.md"
                    with open(AI_NEWS_PATH, "r") as file:
                        markdown_content = file.read()

                    #.Display the markdown content in.Streamlit
                    st.markdown(markdown_content, unsafe_allow_html=True)
                except FileNotFoundError:
                    st.error(f"News Not Generated or File not found: {AI_NEWS_PATH}")
                except Exception as e:
                    st.error(f"An error occurred: {str(e)}")