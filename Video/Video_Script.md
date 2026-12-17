# Project video: narration script

Video: `Project_Explained.mp4` (12 min 19 s, 1920x1080, voice: Microsoft David).

## 1. Machine Learning Based Early Task Failure Prediction  (0:00)

Welcome. In this video we explain our whole project in simple words. The title is: Machine Learning Based Early Task Failure Prediction and Resource Aware VM Recommendation. We cover the problem, the data, the models, the results, and the VM recommender that brings it all together.

## 2. The problem  (0:19)

A cluster is a big shared computer. Many users send programs to it, and each program is called a job. For every job, the user must say how much time and memory it needs. Some jobs fail, run out of time or run out of memory, and their resources are wasted. And most jobs ask for far more than they use, which blocks the cluster and costs money. So our goal is: when a job is submitted, predict whether it will fail, and how much time and memory it really needs. Then we use these predictions to recommend the cheapest machine that is still big enough.

## 3. Our three parts  (0:55)

The project has three parts. Part one, classification, predicts the outcome: completed, failed, timeout, or out of memory. Part two, regression, predicts two numbers: the runtime and the peak memory. Part three, the VM recommender, uses both models to choose the cheapest machine for each job.

## 4. The data: six months of real jobs  (1:18)

Our data is six months of real jobs, from January to June 2024. That is 23.5 million rows, and we keep 22.76 million jobs, almost 97 percent. Cancelled jobs are removed, because a person stopped them, so they cannot be predicted. At submission we know the request: time limit, memory, CPUs, GPUs, user, partition and time of day. The real runtime, memory and CPU time are only known after the job ends. A fair model may only use what is known at submission.

## 5. EDA 1: the outcomes are very unbalanced  (1:54)

First we explore the data. This is called E D A. 89 percent of jobs complete. 8.9 percent fail, 1.7 percent time out, and only 0.3 percent run out of memory. A model that always says completed would be right 89 percent of the time, but useless. So we use macro F1, which gives every outcome the same importance. This also explains why threshold tuning helps later: without it, models almost never predict the small outcomes.

## 6. EDA 2: the outcome mix changes from month to month  (2:26)

The next finding matters for everything that follows. The share of failed jobs changes a lot: 25 percent in January, 3 percent in March, 4.3 percent in May, and 9.5 percent in June. So the future does not look exactly like the past. A model trained on old months meets a new situation in a new month. We will see this effect again and again.

## 7. EDA 3: runtime and memory are very skewed  (2:50)

Now the two numbers we want to predict: runtime and memory. On the left are the raw values. Most jobs are small, but a few are huge. The biggest one percent of jobs use almost a quarter of all runtime. On the right, after taking the logarithm, the shape is much more balanced. So our regression models learn the logarithm. This was a big improvement in the regression part.

## 8. EDA 4: users ask for much more than they use  (3:16)

How much of their request do jobs really use? The typical job uses only 8.6 percent of its time limit, and about half of its memory request. 58 percent of jobs use less than one tenth of the time they asked for. This is the waste that our VM recommender will remove.

## 9. EDA 5: jobs repeat, so history is the best clue  (3:34)

This is the strongest finding of the E D A. 97 to 99 percent of jobs have an earlier job with exactly the same settings. It is often the same script, run again. That last similar job predicts the new runtime much better than the time limit. For memory, the request tells almost nothing, but the last similar job tells a lot. Outcomes repeat too: after a failed job, 75 percent of the next similar jobs also fail. So we build history features from the user's earlier jobs and from earlier jobs with the same settings.

## 10. No cheating: only use what is known at submission  (4:09)

But we must not cheat. This is called avoiding data leakage. The history may only use jobs that had already finished before the new job was submitted. Columns known only later are never used. CPU time, for example, has a correlation of 0.94 with runtime, but it is not known at submission. So every result in this video could really be made at submission time.

## 11. Two ways to test a model  (4:34)

We test every model in two ways. The classroom setup is a random split. Training and test jobs are mixed from all six months. The realistic setup is how the model would really be used: train on January to April, choose settings on May, and test on June, a month the model has never seen. Realistic scores are lower, but they are the honest ones, because real use always asks about the future.

## 12. Part 1: Classification, step by step  (5:00)

For classification we compared ten algorithms, from logistic regression and naive bayes to random forest and gradient boosting. First with default settings, then tuned with grid search and Optuna. Because the outcomes are unbalanced, we tried SMOTE, class weights and threshold tuning. Then stacking, feature selection, and training on millions of jobs. Every step was scored with macro F1. Only threshold tuning helped every time. SMOTE and class weights mostly made things worse.

## 13. Classification results (macro F1)  (5:33)

Here are the classification results. In the classroom setup, a simple rule that repeats the last outcome gets 0.54. Our best model, a tuned Light G B M on four million jobs, gets 0.836. In the realistic setup, on June, the simple rule gets 0.54 and the best model about 0.60. For the simpler question, will the job complete or not, the realistic score is 0.85. The gap comes from the monthly changes we saw in the E D A: timeouts and out of memory jobs in a new month are hard to predict.

## 14. What helped the classifier most  (6:10)

What helped most? Clearly the history features: classroom 0.69 to 0.78, and realistic 0.46 to 0.57. More training data and threshold tuning helped too. SMOTE, class weights and stacking did not help.

## 15. Part 2: Regression, step by step  (6:28)

Part two is regression. We predict the runtime in seconds and the peak memory in megabytes. We used the same algorithms and the same stages as for classification. The key step was learning the logarithm of the value instead of the raw value. We score with R squared on the log scale. One is perfect, zero is no better than guessing the average. We also check how many predictions land between half and double the real value.

## 16. Regression results (R2, log scale)  (6:55)

Here are the regression results: raw target, log target, and our final model. The log target helps every time, by up to 0.18. Our final models reach 0.93 for runtime and 0.89 for memory in the classroom setup. On future jobs in June they reach 0.77 for runtime and 0.74 for memory. All four are above our target of 0.70, even on future jobs.

## 17. Improvements for future jobs (June R2)  (7:24)

We then tried extra ideas for future jobs. Share of the request, more history features, the Huber loss, averaging three models, and retraining with the newest month. Each helps a little. Together they raise June from 0.75 to 0.78 for runtime, and from 0.74 to 0.77 for memory.

## 18. Does more data help? We tested up to all jobs  (7:47)

Why not simply train on all the data? We tested it, from fifty thousand jobs up to all sixteen million training jobs. In the classroom setup the score keeps rising. In the realistic setup it stays flat, and for memory it even drops. The extra jobs all come from old months, so they teach the model about the past, not about June. What does help is newer data: adding May improved June in five of six cases.

## 19. Part 3: The VM recommender  (8:15)

Now the third part: the VM recommender. When a job arrives, the classifier predicts its outcome. If it predicts a failure, the job is flagged, so no machine is wasted on it. If it predicts completed, the regression models predict the memory and time it needs. We add a safety margin, but never more than the user asked for. Then we pick the cheapest machine that holds the memory, CPUs and GPUs, and the shortest time block that covers the runtime. The regression learns only from completed jobs, because only they show the real need.

## 20. Our VM catalogue (assumed prices)  (8:51)

This is our simple catalogue of machines. General machines have two gigabytes per CPU, memory machines eight, and there are GPU machines. Prices follow one assumed formula: one cent per CPU, half a cent per gigabyte, and eighty cents per GPU, per hour. A machine is booked for a time block, from one hour to one week. Cost is price per hour times hours.

## 21. Safety margin: cost versus safety  (9:17)

How big should the safety margin be? A small margin is cheap, but more jobs do not fit. A big margin is safe, but costs more. We choose the cheapest margins that fit at least 95 percent of completed jobs in May. Runtime is harder to predict, so it gets the bigger margin: in the realistic setup, four times the predicted time, and no extra memory.

## 22. How much burden is removed? (completed June jobs)  (9:42)

So how much does the recommender save? On completed June jobs, the cost falls to 4.3 percent of the request. That is almost 96 percent less. Booked memory falls by 73 percent, and booked hours by 74 percent. With perfect knowledge the best possible is 2.8 percent, so we get about 98 percent of the maximum possible saving. Copying the last similar job only reaches 12.4 percent, almost three times our cost.

## 23. Policies compared (realistic setup, all June jobs)  (10:13)

We compared four policies on all June jobs. Booking the request costs the most, but almost every job fits. Blocking flagged jobs is cheapest, at 4.1 percent, but it wrongly blocks 4.7 percent of good jobs. Letting flagged jobs keep their request blocks nothing and still costs only 8.7 percent. In both, about 7 percent of completed jobs get a machine that is too small. That is the price of the saving.

## 24. Example: one new job  (10:42)

Here is a real example from June. The user asked for two gigabytes and seventy two hours. The classifier predicts completed. The regression predicts only 0.93 gigabytes and 1.85 hours. With the margin, four times 1.85 is about 7.4 hours, so we book the smallest machine for 8 hours: sixteen cents instead of one dollar forty four. Another job asked for 15.6 gigabytes and 51 hours. It is predicted to fail, so it is flagged for checking.

## 25. Honest limits  (11:15)

Now our honest limits. Future months differ, so realistic scores are lower than classroom scores. About seven percent of completed jobs would need a bigger machine, and rerunning them is not counted. Blocking flagged jobs loses some good jobs, so keeping their request is safer. New users without history are much harder. CPUs and GPUs are not predicted, and machine prices are assumed.

## 26. Summary  (11:42)

To sum up. Classification reaches macro F1 0.84 in the classroom and 0.60 on future jobs, or 0.85 for completed versus not. Regression reaches R squared from 0.74 to 0.93, above 0.70 in every case. The key ideas were history features, the log target, threshold tuning, and newer data. The VM recommender cuts booked cost by about 93 to 96 percent, close to the best possible. Thank you for watching.
