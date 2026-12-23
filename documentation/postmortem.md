# Postmortem

## Task table

| Task | Rating | Evidence | What I had to supply or catch |
| --- | --- | --- | --- |
| Brainstorming research questions | left more to be desired | Prompts 1–2 | I could argue that I spend more time for the same result using this method. |
| Refining the problem statements | useful with supervision | Prompt 9 | It helps with catching mistakes. However, the wording is clunky so I had to revise them myself. |
| Searching for data | strong partner | Prompts 3–4 | Saved me a lot of time as I was not aware of the existence of the dataset beforehand. |
| Checking data viability | left more to be desired | Prompt 7 | Showed false concerns accompanied by other issues with the data. |
| Collecting data and recording provenance | strong partner | Prompt 11 | Counts matched the publisher and it marked what it couldn't verify. |
| Cleaning and preprocessing | strong partner | Prompts 16–18 | Stopped instead of saving a bad result. |
| Building the codebook | strong partner | Prompt 25 | The codebook functions as intended. |
| Exploratory analysis | useful with supervision | Prompts 25, 38, 39 | Need narrowing. |
| Prototyping the visualizations | useful with supervision | Prompts 35–36 | Visualized my imagination. Worked well. Had some hiccups. |
| The interactive HTML report | strong partner | Prompts 71–73 | I could not do this by myself (not even close) so this output is impressive. Moreover, it is high quality. |
| Regression models | useful with supervision | Prompts 44, 50 | Coded regression. Had some issues. |
| Version control and GitHub | useful with supervision | Prompt 12 | Worked well. Saves time not needing to manually type in the terminal or copy commands from Claude chat. Blocked session cost me though. |
| The replication package | useful with supervision | Prompts 53, 54, 58 | Worked well. The code works. Had its issues though. |
| The static report in LaTeX | strong partner | Prompts 62–63 | I do not know LaTeX but judging from the output it worked amazing. |
| Preparing the presentation | left more to be desired | n/a | If the presentation was worth more of the grade percentage, I would have spent a majority of my time doing it manually. AI misses a lot of nuance in the interpretation so I minimized its role. |

## Six answers

### 1. Where was the assistant the strongest partner, and what about that task made it so?

Claude Code was strongest at cleaning. At step 36 a cleaning rule produced an absurd result. It stopped before saving and showed me the effect and left the decision to me. It also refused to choose an option by its correlation with the outcome because that would have tilted the data toward the answer I was testing for. Later it planted faults in the data to see whether its own validator would catch them. I think cleaning suited it because the results can be counted. It could predict a number and check it and stop when the two didn't match. Brainstorming has no check like that. The angle that made the project mine was the limo and taxi dispatcher and that came from me.

### 2. Where did it leave the most to be desired, and what did that cost me?

The viability check was the weakest. I ran the scorecard with some placeholders still empty. Claude Code filled the gaps with its own definitions and reported three concerns that weren't real. The cost was a wrong turn. I nearly went looking for new data to fix problems I didn't have. It rescored the project once I supplied the course's definitions. The empty placeholders were my mistake but I needed it to tell me they were empty instead of guessing.

### 3. One mistake I caught, and one I nearly missed

I caught the overdue-flights figure. Every numeric check had passed but the line didn't connect. I only knew because I looked at the picture. After that I set a rule that the saved image itself has to be checked.

I nearly missed the stale PDF. It was older than my source file and would have gone public with a sentence saying the opposite of what I meant. Claude Code caught it and reported about 50 differences. I was better at seeing that a picture looked wrong. It was better at comparing two long files. The project needed both kinds of checking.

### 4. An early prompt and a late one

Prompt 1 asked for help brainstorming questions and left most of the judgment open. Prompt 53 was for the first fresh-copy test. It named what must not change and said what to verify and asked for proof. That test failed with 14 problems. The failure was useful because each problem could be found and fixed. A later independent test matched all 79 outputs.

The improvement isn't all mine. A chat assistant helped me fill in the prompt cards. Some of the early errors came from those prompts and not from Claude Code.

### 5. What I could now do without an assistant, and what I could not

I could now frame a problem statement and read a figure. I could explain a slope with "all else held constant" and spot a finding that claims too much. That last one surprised me because two of my own findings claimed more than the tables showed. One of them took three rewrites. I still couldn't write the build script or the checksums or the LaTeX by myself. I can say what each one is for and tell when its output looks wrong. I couldn't produce any of them from a blank file.

### 6. Three sentences for a student starting this project next term

Look at every figure and output yourself because passing numbers don't mean the visual is right. Write each finding from the whole table and not from the two most striking rows. Fill in every placeholder before you run a prompt or the AI will fill it in for you.