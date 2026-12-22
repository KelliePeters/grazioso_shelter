# client-server-development
Full stack project using MongoDB, Python, Pymongo, and the Dash framework

## How do you write programs that are maintainable, readable, and adaptable?

One approach to creating programs that are maintainable, readable, and adaptable is to use an MVC architecture approach.  In this project I used a MongoDB to store large amounts of unsctructured data in document objects.  MongoDB queries were built to perform simple CRUD operations on the data.  These queries were then used to help build a Python module that provided authentication, connection to a specified mongodb, and CRUD functionality for (Create, Read, Update, and Delete) records.  This Python module can also be re-used in other libraries/tools in the future that support Python modules, like UI projects.    
 
## How do you approach a problem as a computer science engineer? 
Understanding a customer's use case and requirements, and what the problem is, would be a great starting point.  The problem should be broken down in to pieces, like - how to store the data, how to easily get the data, how to manipulate the data, and how to present the data so it can be sorted, and filtered.  Breaking the problem down in to small pieces, and solving those pieces, helps with building a re-usable, maintainable solution.  In this case the customer needed a visual dashboard that supported a way for them to sort, and filter some specific data. In the future if I am trying to solve a customer problem that is similar to this, I can take the same approach and use an MVC architecture as the approach.

## What do computer science engineers do, and why does it matter?

Computer science engineers solve problems with code.  They develop solutions to problems that other non-technical people would otherwise not be able to do.  They make solutions electronic, and easy to use.  My work on this project provided a visual solution to save the Grazioso Salvare data analysts time.  It allowed them to see, and filter data based on specific criteria, as opposed to doing this with direct queries to a DB, without a visual representation.  This solution provided them with ways to also sort the data. This solution made their data analysts jobs much easier.  

