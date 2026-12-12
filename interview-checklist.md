# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

MODULE 1

1.

FinnacleDesk is a Finance Help Desk application. We have divided it into different files so that each file handles a particular task.

When a user asks something on the chat page, main.py runs the application and handler.py handles the user's question. Then it calls gemini_client.py, which sends the question to Gemini and gets the response.

We kept everything separate because it makes the code easier to manage, understand, and test. Also, if we need to make changes, we can work on one part without affecting the whole application.

4.

Sometimes the Gemini API might fail or not respond properly. In that case, our application automatically tries again, up to 3 times.

We use something called exponential backoff. It simply means that we increase the waiting time after each failure.

First failure – wait for 1 second.

Second failure – wait for 2 seconds.

Third attempt – our final try.

If it still fails, we raise an error so the application can handle it properly instead of crashing.

During my testing, the first attempt failed with a 503 error, but the second attempt worked successfully.
  
5.
We send the employee's question along with some system instructions to Gemini. These instructions help the model understand what kind of response it should give.

We keep our API key safely inside the .env file and access it using an environment variable. We don't print or expose it anywhere in the application.


7.

I used LangSmith to monitor AI calls, token usage, response time, and cost.

According to my dashboard, there were 8 AI calls in the last 7 days. Out of these, 7 succeeded and 1 failed, giving an error rate of 13%.

The median response time was 1.81 seconds, while the 99th percentile response time was 3.11 seconds. The total token usage was 485 tokens, and the total cost was less than $0.01 for all 8 calls.

In one individual test, the response used 81 tokens and took 1.8 seconds.

This helps me understand how quickly the application responds and monitor its AI usage and cost.

8.

I built FinnacleDesk, a Finance Help Desk application that helps employees get answers to their queries. In Module 1, I connected the application to Gemini and implemented token tracking, response-time tracking, and automatic retries.


MODULE 2:

2.

I use RAG to ground Gemini's answers in the Finance handbook. Chroma retrieves relevant passages, and found_rule_ids() ensures that only rule IDs actually found during retrieval are displayed as sources. For example, FIN-099 cannot be displayed as a valid source if it wasn't retrieved.


6.

I use embeddings and vector search. Handbook rules and user questions are converted into numerical vectors. Chroma retrieves the five closest passages using cosine distance. This allows the system to find relevant information based on meaning rather than exact keyword matching.

7.

I monitor cost and performance using LangSmith. In one example, handbook retrieval took 1.5 seconds, Gemini took 920 milliseconds, and the complete response took 2.4 seconds. Gemini used 400 tokens and made one AI call.

My seven-day LangSmith dashboard showed 22 traces, 4.4K total tokens, P50 latency of 1.14 seconds, P99 latency of 4.55 seconds and total cost below $0.01.

8.

I built FinnacleDesk, a Finance Help Desk application.
- Module 1: Gemini integration, token tracking, latency tracking and retry handling.
- Module 2: RAG implementation using handbook splitting, Chroma vector search and source validation.
I used Kiro for structured development, reviewed its plans and generated code, ran automated tests and maintained Git commits and tags for each module.