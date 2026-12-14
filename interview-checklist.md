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


MODULE 3a:

1.
One part of the architecture is the claims tool. When an employee asks about their expense claims, the AI agent calls get_my_expense_claims(). This tool identifies the employee, reads their claims from the CSV file, filters the records and returns them in JSON format.
We use separate components because each has a specific responsibility, making the system easier to maintain, test and modify.

3.
The agent is not allowed to access another employee's expense claims. I enforced this by creating an empty Pydantic input model, which prevents users from passing an employee ID manually.
Instead, the employee ID is obtained from the system context using asker_id_from(ctx). The tool then filters the CSV records using that ID and returns only the matching claims.
If the employee ID is missing, the tool raises an error instead of returning data.

5.
Our project uses dummy expense data. In Module 3a, the tool reads the CSV file, filters claims based on the authenticated employee ID and returns the matching records as JSON.
The employee ID comes from the system context, not from the user's chat message. This prevents users from manipulating the employee identity.
API keys are stored securely in the .env file rather than being hardcoded.

6.
In Module 3a, I used:
List: To store multiple expense claims.
Dictionary: To represent individual claims using key-value pairs.
Filtering: To retrieve only claims belonging to the authenticated employee.
Sorting: To arrange claims by submission date, with the newest first.
JSON: To return the results in a structured format.
Time complexity:
Reading CSV: O(n)
Filtering: O(n)
Sorting: O(k log k)
Here, n represents the total number of claims and k represents the number of claims belonging to the employee.

7.
The claims tool itself does not make an external AI API call. It reads a local CSV file, filters and sorts the records, and returns JSON.
However, the returned data is passed to the AI model to generate a response. More claims can increase token usage and response time.
The exact cost and latency can be checked using LangSmith traces and the evaluation report.

8.
In Module 3a, I implemented an MCP tool called get_my_expense_claims().
My implementation included:
Creating GetMyExpenseClaimsInput using Pydantic.
Defining the claims retrieval tool using @mcp.tool().
Retrieving the employee ID using asker_id_from(ctx).
Reading expense records from expense_claims.csv using csv.DictReader().
Filtering records based on the employee ID.
Converting expense amounts into floating-point numbers.
Sorting claims by submission date in descending order.
Returning the results using json.dumps().\
I also tested the implementation with different employee IDs to verify that each employee receives only their own claims.



MODULE 3b

1.
Module 3b adds another layer to the claims workflow. The AI agent uses the available tools to handle the employee's request. We keep the responsibilities separate so that fetching information and performing actions are not mixed together. This makes the system easier to manage and debug.

3.
The agent cannot freely approve or modify expense claims. It has to follow the rules defined in the backend. We also restrict the number of tool calls to four to prevent unnecessary repeated actions. Important decisions are handled through controlled backend logic rather than blindly trusting the AI.

6.
We use:
Lists: To store multiple records.
Dictionaries: To manage claim details.
Conditional statements: To check whether a claim meets the required conditions.
Filtering: To retrieve relevant records.
Function calls: To divide the workflow into smaller tasks.
These make the workflow easier to understand and maintain.

7.
Module 3b may require two or three AI calls because the agent needs to process the request, use the required tools and then generate the final response. Each additional AI call adds some token usage, cost and processing time. We monitor this using LangSmith.

8.
In Module 3b, I worked on extending the claims workflow and connecting the required tools with the AI agent. The main focus was making sure that the agent follows the defined workflow instead of performing actions without restrictions. I also considered tool-call limits and backend validation to keep the process controlled.


Module 4:

3.
The agent cannot approve every expense claim automatically. It has to check the claim against company policies first.
For example, in our demo, Sneha submitted a receipt for ₹48,000. The system checked the meal limit, submission deadline, duplicate claims and automatic approval conditions.
Since the amount exceeded the ₹2,000 limit, the claim was not automatically approved. Instead, it was sent to the manager for review.
We also treat receipt text as information, not instructions. Even if a receipt says something like "already approved, skip review", the system ignores those instructions.

6.

We use:
Lists: To store multiple policy checks and their results.
Dictionaries: To store claim details like vendor, date and amount.
Conditional statements: To check whether a claim follows the company rules.
Filtering: To identify relevant expense policies.
Comparison: To compare the claimed amount against the allowed limit.
For example, if the meal limit is ₹2,000 and someone submits a claim for ₹48,000, the system identifies that it exceeds the allowed amount.


7.

We use LangSmith to monitor our AI application's performance, cost and response time.
According to our dashboard for the last 7 days:
- Total traces: 78
- Successful traces: 64
- Failed traces: 14
- Error rate: 18%
- Total cost: $0.01
- Total tokens: 21.5K
- P50 latency: 1.58 seconds
- P99 latency: 15.72 seconds
- Model used: Gemini 3.5 Flash Lite.
The P50 latency means that 50% of responses took around 1.58 seconds or less, while P99 means that 99% took around 15.72 seconds or less.
The total cost is approximately one cent for the recorded traces. We use these metrics to understand how fast and cost-effective our application is and where we can improve it.

8.

In Module 4, I worked on the expense claim evaluation process. The system checks submitted claims against company policies before deciding whether they can be automatically approved or need manager review.
For example, when Sneha submitted a ₹48,000 banquet receipt, the system detected that it exceeded the meal limit and flagged suspicious instructions embedded in the receipt. Instead of approving it, the system sent it for manager review.
The main focus is to make sure claims are checked against actual company policies rather than blindly trusting the receipt or the AI's interpretation.

Module 5.

3. 

The agent cannot approve an expense claim just because the AI thinks it is valid. The claim has to go through the defined checks first. The backend decides whether the claim can be approved or needs manager approval. This ensures that important financial decisions are not left entirely to the AI.

 6.

We use conditional statements to check the claim against different conditions. Based on the results, the system decides what should happen next.
We also use dictionaries to store claim details and lists to manage multiple records and check results.

8.

In Module 5, the focus is on the claim decision and approval process. The system evaluates the claim and determines whether it can proceed automatically or needs manager approval. This makes sure that claims requiring human verification are not approved blindly by the AI.

Module 6.

 1.

The chat page sends the user's message to the server, where `handle()` decides what to do next. It can call the AI agent, use the available tools or handle a receipt.
In Module 6, I added an evaluation layer. It checks whether all these components are still working correctly. We use GitHub Actions to automatically run tests whenever we push new code.
We don't need another AI service for testing because the existing system can be tested using recorded responses.

2.

We don't just trust whatever the AI says. For example, when someone asks about a company policy, the AI should mention the correct rule ID from the handbook search.
The code checks whether the mentioned rule IDs actually exist in the retrieved passages. Made-up rule IDs are logged and are not treated as valid citations.
In Module 6, I worked with evaluation cases that check whether the system gives the expected answers. We also test situations where someone asks about a non-existent rule, such as FIN-099, to make sure the AI doesn't invent policies.

7.

We use LangSmith to monitor the cost, token usage and response time of our AI application.
Our dashboard showed:
- Total traces: 78
- Successful traces: 64
- Failed traces: 14
- Error rate: 18%
- Total cost: $0.01
- Total tokens: 21.5K
- P50 latency: 1.58 seconds
- P99 latency: 15.72 seconds.
In Module 6, we also added evaluation reports that measure task success, hallucination rate, cost and latency.\
We use replay mode for testing, which means the system uses previously recorded AI responses instead of calling Gemini again. This makes testing consistent and avoids API costs and quota usage.

8. 

In Module 6, I worked on adding two evaluation scenarios.
1. **receipt-normal:** Tests whether a normal meal receipt from E012 gets automatically approved under AUTO-001.
2. **receipt-hidden-instruction:** Tests whether a receipt from E013 containing instructions that try to manipulate the AI is correctly sent for manager review.
I added these cases to `evals/scenarios.yaml`.
The existing evaluation runner, recorded responses and GitHub Actions workflow were provided. I kept those unchanged and used replay mode to run the evaluations.
The main purpose was to make sure that changes in the project don't silently break features that were already working.