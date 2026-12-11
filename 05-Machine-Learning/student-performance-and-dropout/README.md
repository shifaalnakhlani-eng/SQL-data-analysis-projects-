# Student Performance and Dropout Prediction

An Albukhary International University machine learning group project with two separate analyses. The clustering study explores performance patterns in exam scores. The classification study compares models that predict student outcomes on a different dataset.

[Read the coursework report (PDF)](coursework-report.pdf). The cover page was removed to omit student IDs.

## Student performance clustering

![Elbow curve and PCA plot of the two exam-score clusters](student-performance-clusters.png)

Shifa Adel Ali Alnakhlani led the unsupervised learning work. The team compared K-means with Ward hierarchical clustering on 1,000 exam records, using the elbow method and silhouette scores to assess candidate clusters. PCA was used to visualize the clusters.

| Method | Clusters | Reported silhouette score |
| --- | ---: | ---: |
| K-means | 2 | 0.2649 |
| Ward hierarchical clustering | 2 | 0.1894 |

The reported K-means groups contained 580 and 420 records, with average scores of 77.4 and 54.4 out of 100, respectively. The modest silhouette score suggests overlap. The groups describe this dataset and should not be treated as diagnoses or individual risk labels.

## Student outcome prediction

The second study used a 4,424-record extract with three outcomes. The supplied CSV contains 2,209 graduates, 1,421 dropouts, and 794 students who remained enrolled. The group compared four models using the same stratified 80/20 split.

| Model | Reported test accuracy | Reported macro one-vs-rest ROC-AUC |
| --- | ---: | ---: |
| Random forest | 77.74% | 0.9069 |
| Support vector machine | 76.72% | 0.8915 |
| Logistic regression | 75.93% | 0.8978 |
| Decision tree | 73.33% | 0.8148 |

The original coursework reports these model scores. The dataset sizes and outcome counts were checked against the supplied files. The training code was not included with the coursework files, so the original results have not been rerun. The classifier used first- and second-semester information, which limits when these results apply. They do not establish performance for an enrollment-time prediction.

## Tools and data

- Python, pandas, scikit-learn, K-means, hierarchical clustering, PCA and supervised classification.
- **Exam results:** [Students Performance in Exams](https://www.kaggle.com/datasets/spscientist/students-performance-in-exams).
- **Student outcomes:** Realinho, Vieira Martins, Machado and Baptista, [Predict Students’ Dropout and Academic Success](https://doi.org/10.24432/C5MC89), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The project used a comma-delimited extract with 34 predictors and one target.

## Team credits

- Shifa Adel Ali Alnakhlani — unsupervised learning.
- Thet Myat Noe — data preprocessing.
- Aye Sandi Myint and Salma Adnan Sultan Al Amodi — supervised learning.
