# Yelp POI recommendation experiment

## Experiment setup

- Sampling: `reservoir` (seed `42`)
- Maximum sampled reviews: 300,000
- Sample cache: reused
- Filtered interactions: 79,698
- Train/test interactions: 53,911 / 25,787
- Users/businesses: 25,787 / 19,381
- Relevance threshold: at least 4.0 stars
- Positive held-out interactions in the local training catalog: 8,913 / 18,250 (48.8% coverage)

## Results

All models were evaluated on the same time-based, leave-one-out test set with K=5. Higher values are better for these ranking metrics.

| Model | Precision@K | Recall@K | NDCG@K |
|---|---:|---:|---:|
| Popularity | 0.0078 | 0.0388 | 0.0243 |
| UserBasedCF | 0.0017 | 0.0086 | 0.0056 |
| MatrixFactorization | 0.0056 | 0.0282 | 0.0168 |

By NDCG@K, **Popularity** performed best in this run (0.0243). This is a comparison on the selected sample, not proof that it is best for every Yelp user.

## Limitations

- uses a cached reservoir sample; its initial creation required a full scan of the review file.
- The temporal split is applied to each user's interactions present in the sampled data; it is not the user's complete Yelp history.
- This experiment measures recovery of a held-out positive review among businesses in the user's detected training city and seen in training, not actual future visits.
- Yelp review activity is an imperfect proxy for visits or preferences.
- Compare the models only under this shared split and candidate catalog.
