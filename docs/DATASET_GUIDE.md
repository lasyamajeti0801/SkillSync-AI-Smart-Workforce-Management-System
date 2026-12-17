# Dataset & Import Templates Documentation

All datasets committed in `datasets/` contain strictly synthetic demonstration data. Organizations import their own production records after installation via authenticated APIs or UI upload forms.

## Synthetic Demonstration Datasets
- `datasets/synthetic_employees.csv`: Synthetic employee directory records for onboarding and testing.
- `datasets/synthetic_workforce_history.csv`: Monthly synthetic departmental project load, utilization, skill gap index, attrition rate, and headcount time series (`is_synthetic_demo=true`).

## Downloadable Organization Templates
- **Employees CSV/Excel**: `GET /api/v1/employees/import-template/` (columns: `first_name`, `last_name`, `email`, `employee_code`, `job_title`, `department_code`, `team_name`, `years_of_experience`, `availability_percentage`).
- **Project Skill Requirements CSV**: `POST /api/v1/projects/<id>/import-requirements/` (columns: `skill_name`, `minimum_proficiency`, `required_headcount`, `is_mandatory`).
- **Resumes**: PDF (`%PDF`) and DOCX ZIP archive uploads validated via magic bytes and 5 MB size caps before parsing.
