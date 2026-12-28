# ATM-Management
A simple Bank Management System with Facial Identification


## Design Concept
- ATM SIMULATION
- FACIAL RECOGNITION AS A PASSCODE
- DATA ANAYLSIS AND STORAGE


## Setup

The app connects to a local MySQL database named `ATM` as `root`. Create the database once, then put your MySQL password in an environment variable before starting the app; it is not stored in the code.

```sh
mysql -u root -p < code/schema.sql
export ATM_DB_PASSWORD='your-password'
cd code
python app_gui.py
```
