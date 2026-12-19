-- Create employee table

CREATE TABLE emp (
    emp_id SERIAL PRIMARY KEY,
    emp_name VARCHAR(100) NOT NULL,
    job_title VARCHAR(50),
    salary NUMERIC(10,2),
    department VARCHAR(50),
    hire_date DATE
);

-- Insert 5 employee records

INSERT INTO emp (emp_name, job_title, salary, department, hire_date)
VALUES ('Rahul Sharma', 'Developer', 45000, 'IT', '2023-01-15');

INSERT INTO emp (emp_name, job_title, salary, department, hire_date)
VALUES ('Priya Verma', 'HR Manager', 55000, 'HR', '2022-06-10');

INSERT INTO emp (emp_name, job_title, salary, department, hire_date)
VALUES ('Amit Kumar', 'DBA', 60000, 'IT', '2021-03-20');

INSERT INTO emp (emp_name, job_title, salary, department, hire_date)
VALUES ('Neha Singh', 'Accountant', 40000, 'Finance', '2023-09-05');

INSERT INTO emp (emp_name, job_title, salary, department, hire_date)
VALUES ('Vikas Patel', 'Team Lead', 75000, 'IT', '2020-11-12');

-- Verify records

SELECT * FROM emp;
