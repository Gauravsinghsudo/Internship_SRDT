CREATE DATABASE company_db;
USE company_db;

CREATE TABLE Employee (
    emp_id INT PRIMARY KEY,
    emp_name VARCHAR(50),
    age INT,
    city VARCHAR(50),
    dept_id INT,
    salary INT,
    gender VARCHAR(10)
);


CREATE TABLE Department (
    dept_id INT PRIMARY KEY,
    dept_name VARCHAR(50),
    location VARCHAR(50)
);

INSERT INTO Department VALUES
(101,'IT','Delhi'),
(102,'HR','Mumbai'),
(103,'Finance','Pune'),
(104,'Sales','Delhi'),
(105,'Marketing','Bangalore'),
(106,'Support','Chennai'),
(107,'Admin','Lucknow');

INSERT INTO Employee VALUES
(2001,'Aman Sharma',24,'Delhi',101,45000,'Male'),
(2002,'Priya Singh',28,'Mumbai',102,52000,'Female'),
(2003,'Rohit Verma',30,'Delhi',101,75000,'Male'),
(2004,'Anita Gupta',26,'Pune',103,48000,'Female'),
(2005,'Mohit Kumar',35,'Lucknow',104,65000,'Male'),
(2006,'Sneha Yadav',29,'Delhi',105,58000,'Female'),
(2007,'Ajay Mishra',31,'Mumbai',101,82000,'Male'),
(2008,'Neha Kapoor',27,'Delhi',102,50000,'Female'),
(2009,'Akash Patel',25,'Ahmedabad',106,40000,'Male'),
(2010,'Pooja Sharma',32,'Bangalore',103,72000,'Female'),
(2011,'Arjun Singh',29,'Delhi',101,90000,'Male'),
(2012,'Kavita Das',23,'Mumbai',104,42000,'Female'),
(2013,'Deepak Jain',34,'Chennai',105,60000,'Male'),
(2014,'Asha Verma',28,'Delhi',101,55000,'Female'),
(2015,'Rahul Roy',33,'Pune',NULL,47000,'Male');

-- Display all records from Employee table.
SELECT * FROM Employee;

-- Display only employee names and salaries. 
SELECT emp_name,salary FROM Employee;

-- Display employee names along with their cities. 
SELECT emp_name,city FROM Employee;

-- Salary greater than 50000.
SELECT * FROM Employee
WHERE salary>50000;

-- Age greater than 25. 
SELECT * FROM Employee
WHERE age>25;

-- Female employees.
SELECT * FROM Employee
WHERE gender='Female';

-- Employees from Delhi.
SELECT * FROM Employee
WHERE city='Delhi';

-- Salary between 40000 and 70000.
SELECT * FROM Employee
WHERE salary BETWEEN 40000 AND 70000;

-- Names start with 'A'.
SELECT * FROM Employee
WHERE emp_name LIKE 'A%';

-- Names end with 'a'.
SELECT * FROM Employee
WHERE emp_name LIKE '%a';

-- Employees from Delhi or Mumbai.
SELECT * FROM Employee
WHERE city IN ('Delhi','Mumbai');

-- Salary not equal to 50000.
SELECT * FROM Employee
WHERE salary<>50000;

-- Salary Ascending. 
SELECT * FROM Employee
ORDER BY salary ASC;

-- Salary Descending
SELECT * FROM Employee
ORDER BY salary DESC;

-- Top 5 highest paid employees
SELECT * FROM Employee
ORDER BY salary DESC
LIMIT 5;

-- Average salary of each department.
SELECT dept_id,AVG(salary)
FROM Employee
GROUP BY dept_id;

-- Maximum salary in each department.
SELECT dept_id,MAX(salary)
FROM Employee
GROUP BY dept_id;

-- Minimum salary in each department. 
SELECT dept_id,MIN(salary)
FROM Employee
GROUP BY dept_id;

-- Total salary department-wise.
SELECT dept_id,SUM(salary)
FROM Employee
GROUP BY dept_id;

-- Departments having more than 3 employees.
SELECT dept_id,COUNT(*)
FROM Employee
GROUP BY dept_id
HAVING COUNT(*)>3;


-- Departments with average salary greater than 50000.
SELECT dept_id,AVG(salary)
FROM Employee
GROUP BY dept_id
HAVING AVG(salary)>50000;

-- Number of employees in each city.
SELECT city,COUNT(*)
FROM Employee
GROUP BY city;

-- Average salary in each city.
SELECT city,AVG(salary)
FROM Employee
GROUP BY city;

-- Total number of employees.
SELECT COUNT(*) FROM Employee;

-- Maximum salary. 
SELECT MAX(salary) FROM Employee;

-- Minimum salary. 
SELECT MIN(salary) FROM Employee;

-- Average salary.
SELECT AVG(salary) FROM Employee;

-- Total salary.
SELECT SUM(salary) FROM Employee;

-- Total male employees.
SELECT COUNT(*)
FROM Employee
WHERE gender='Male';

-- Total female employees.
SELECT COUNT(*)
FROM Employee
WHERE gender='Female';
 
 -- Employee names with department names.
SELECT e.emp_name,d.dept_name
FROM Employee e
JOIN Department d
ON e.dept_id=d.dept_id;

-- Employee names with department locations.
SELECT e.*
FROM Employee e
JOIN Department d
ON e.dept_id=d.dept_id
WHERE d.dept_name='IT';

-- emplyee in IT dept 
SELECT e.*
FROM Employee e
JOIN Department d
ON e.dept_id=d.dept_id
WHERE d.dept_name='IT';

-- Employees with department details.
SELECT *
FROM Employee e
JOIN Department d
ON e.dept_id=d.dept_id; 

-- All departments with employees.
SELECT *
FROM Department d
LEFT JOIN Employee e
ON d.dept_id=e.dept_id;

-- all employee without department
	SELECT *
FROM Employee
WHERE dept_id IS NULL; 

-- Department-wise employee count using JOIN.
SELECT d.dept_name,COUNT(e.emp_id)
FROM Department d
LEFT JOIN Employee e
ON d.dept_id=e.dept_id
GROUP BY d.dept_name;

-- Highest salary employee in each department.
SELECT d.dept_name,
MAX(e.salary)
FROM Employee e
JOIN Department d
ON e.dept_id=d.dept_id
GROUP BY d.dept_name;

-- Employee name, salary, department name and location.
SELECT e.emp_name,
e.salary,
d.dept_name,
d.location
FROM Employee e
JOIN Department d
ON e.dept_id=d.dept_id;

-- Employees working in departments located in Delhi.
SELECT e.*
FROM Employee e
JOIN Department d
ON e.dept_id=d.dept_id
WHERE d.location='Delhi';

-- Total salary paid in each department.
SELECT d.dept_name,
SUM(e.salary)
FROM Employee e
JOIN Department d
ON e.dept_id=d.dept_id
GROUP BY d.dept_name;

-- Departments having more than 5 employees.
SELECT d.dept_name,
COUNT(e.emp_id)
FROM Department d
JOIN Employee e
ON d.dept_id=e.dept_id
GROUP BY d.dept_name
HAVING COUNT(e.emp_id)>5;

-- Department having highest average salary.
SELECT d.dept_name,
AVG(e.salary) AS avg_salary
FROM Employee e
JOIN Department d
ON e.dept_id=d.dept_id
GROUP BY d.dept_name
ORDER BY avg_salary DESC
LIMIT 1;

-- Department with maximum employees.
SELECT d.dept_name,
COUNT(e.emp_id) AS total_emp
FROM Department d
JOIN Employee e
ON d.dept_id=e.dept_id
GROUP BY d.dept_name
ORDER BY total_emp DESC
LIMIT 1;

-- Employees whose age is greater than average age
SELECT *
FROM Employee
WHERE age>
(
SELECT AVG(age)
FROM Employee
);

-- Employees whose salary is above their department's average salary.
SELECT *
FROM Employee e
WHERE salary>
(
SELECT AVG(salary)
FROM Employee
WHERE dept_id=e.dept_id
);


