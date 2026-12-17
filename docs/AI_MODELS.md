# SkillSync AI – Machine Learning & Optimization Documentation

Every AI service runs independently under `ai_engine/` with documented inputs, outputs, validation metrics, limitations, and explicit human-in-the-loop safeguards.

| Component | Module | Algorithm / Runtime | Output & Metrics |
|---|---|---|---|
| Resume Parser | `ai_engine/resume_parser/` | PDF/DOCX extractors + boundary regex NLP + spaCy optional runtime | Extracted skills, education, years of experience; Micro-F1 evaluated |
| Skill Embeddings | `ai_engine/skill_analysis/embeddings.py` | Sentence Transformers (`all-MiniLM-L6-v2`) / deterministic char-ngram L2 vectors | Normalized embeddings for cosine similarity |
| Employee Matcher | `ai_engine/employee_matching/matcher.py` | Weighted semantic cosine similarity + proficiency + availability + experience | Bounded score [0–100], missing mandatory skills, human-approval rationale |
| Skill Clustering | `ai_engine/skill_analysis/clustering.py` | Scikit-learn `StandardScaler` + `KMeans` | Cluster cohorts + Silhouette score |
| Course Recommender | `ai_engine/recommendations/course_recommender.py` | Content-based filtering over gap priority & course semantic similarity | Relevance score [0–100], priority tier, addressed gaps |
| Training Predictor | `ai_engine/recommendations/training_predictor.py` | Scikit-learn `RandomForestClassifier` | Training urgency probability + held-out Precision, Recall, F1 |
| Demand Forecaster | `ai_engine/forecasting/demand_forecaster.py` | `XGBoost` (`XGBRegressor`) on lag/rolling timeseries | Projected headcount, 90% CI (`±1.645*RMSE`), MAE, RMSE |
| Explainability | `ai_engine/explainability/shap_explainer.py` | `shap.TreeExplainer` | Per-feature Shapley contributions & global `mean(|SHAP|)` |
| Resource Allocator | `ai_engine/optimization/allocator.py` | Google OR-Tools `SCIP` MILP solver | Capacity-constrained multi-project assignment plan |

## Ethical AI & Baseline Transparency Guardrails
- **No Automated Employment Decisions**: SkillSync AI never automates termination, promotion, or compensation. All allocation, hiring, and training predictions carry `advisory_only=true` and require human decision-maker sign-off.
- **Explicit Synthetic Baseline Labeling**: When tenant historical records are below minimum sample thresholds, calibration and baseline runs explicitly report `is_synthetic_baseline=true`.
- **Evaluated Metrics Only**: Metrics are measured live via `ai_engine/model_evaluation.py` and logged to `AIModelVersion`.
