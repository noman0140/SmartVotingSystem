CREATE DATABASE SmartVotingSystem2;
GO
USE SmartVotingSystem2;
GO


CREATE TABLE Candidate (
    CandidateID INT IDENTITY(1,1) PRIMARY KEY,
    Name NVARCHAR(100) NOT NULL,
    Party NVARCHAR(100) NOT NULL,
    Symbol NVARCHAR(50) NOT NULL
);

CREATE TABLE Voter (
    NID NVARCHAR(20) PRIMARY KEY,
    Name NVARCHAR(100) NOT NULL,
    Password NVARCHAR(100) NOT NULL, 
    HasVoted BIT DEFAULT 0
);


CREATE TABLE Vote (
    VoteID INT IDENTITY(1,1) PRIMARY KEY,
    NID NVARCHAR(20) NOT NULL,
    CandidateID INT NOT NULL,
    Timestamp DATETIME DEFAULT GETDATE(),
    FOREIGN KEY (NID) REFERENCES Voter(NID),
    FOREIGN KEY (CandidateID) REFERENCES Candidate(CandidateID)
);

CREATE TABLE Admin (
    AdminID INT IDENTITY(1,1) PRIMARY KEY,
    Username NVARCHAR(50) NOT NULL UNIQUE,
    Password NVARCHAR(100) NOT NULL
);


INSERT INTO Candidate (Name, Party, Symbol) VALUES
('Rahim Uddin', 'BNP', 'Sheaf of Paddy'),
('Karim Hossain', 'Jamaat', 'Balance Scale'),
('Sadia Akter', 'NCP', 'Water Lily');


INSERT INTO Voter (NID, Name, Password) VALUES
('1000000001', 'Noman', 'pass123'),
('1000000002', 'Abu Ubaydha', 'pass123'),
('1000000003', 'Fariha', 'pass123'),
('1000000004', 'Hasan', 'pass123'),
('1000000005', 'Rafiq', 'pass123'),
('1000000006', 'Sadia', 'pass123'),
('1000000007', 'Mahmud', 'pass123'),
('1000000008', 'Shamim', 'pass123'),
('1000000009', 'Tania', 'pass123'),
('1000000010', 'Imran', 'pass123');



INSERT INTO Admin (Username, Password) VALUES
('Noman', 'admin123'),
('AbuUbaydha', 'admin123'),
('Fariha', 'admin123');




SELECT * FROM Candidate;
SELECT * FROM Voter;
SELECT * FROM Admin;


SELECT 
    c.CandidateID,
    c.Name AS CandidateName,
    c.Party,
    c.Symbol,
    COUNT(v.VoteID) AS TotalVotes
FROM Candidate c
LEFT JOIN Vote v ON c.CandidateID = v.CandidateID
GROUP BY c.CandidateID, c.Name, c.Party, c.Symbol
ORDER BY TotalVotes DESC;

