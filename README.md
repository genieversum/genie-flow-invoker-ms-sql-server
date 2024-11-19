# Genie Flow Invoker MS SQL Server

This invoker package includes interfaces to Microsoft SQL Server.

## Install


## Server Configuration

## Limiting return values
To prevent these invokers from flooding the system, it is important to limit the number of
records that are returned. There are two ways of doing this: put an absolute cap on the total
number of records returned, or use a form of 'pagination' where only a limited number of
records is returned and the flow can return to the same query to obtain the next 'page' of
records.

### Absolute number of rows
By specifying the attribute `top`, only the specified number of records will be returned.
A default can be specified with the configuration of the invoker.

If no `top` has been specified, these invokers will automatically start paginating the results.
That means, in practice, that if a total of 100 records needs to be returned in one go,
one would have to specify `top` to be 100. In that case, no pagination is applied.

### Pagination
The size of a page defaults to 24, but this can be set between 1 (a single record) to 1000
(1000 records) in one page, in the `meta.yaml` file.

Pagination is active by default, when no `top` has been specified. If `top` has been specified
one can switch on pagination by specifying `page_size`.

## Return values
Records are returned as JSON objects with a key for every column and their accompanying value.

If pagination is active, the return values will be put inside a `Page` object. Something 
like:

```json
{
  "page": 1,
  "results": [
    {
      "col1": "value",
    }
  ],
  "last_page": true
}

```
Which would indicate a page with number 1, one records in the results and an indicator showing
that this is the final page in the results.

Without pagination, the return value would look like:

```json
{
  "results": [
    {
      "col1": "value",
      "col2": 1234
    },
    {
      "col1": "another value",
      "col2": 5678
    }
  ]
}
```

Here we have just one list of two records, each with the same columns but different values. 

## Retrieve from table
This invoker retrieves records from an existing table.

An optional sort order can be given, where the fields to sort by (ascending or descending)
can be specified.

Besides the `top` and `page_size` attributes, this invoker has one optional configuration
element:

`sort_order`
: The order in which records should be returned is specified by a list of column names.
Columns should be stated in decreasing level of precedence. By default, the columns are
ordered in Ascending order. Ordering in Descending order can be achieved by prepending
the column name with a `-` sign.

## Store into table
This invoker will store values into a table. The data expected is either a simple dictionary
stating all (required) columns and their value, or a list of such objects.

Configuration of this store invoker can potentially contain a list of columns that form the
primary key of the table. This means that a verification is done (by the server) to make sure
that new records will have a unique set of values for those columns.

If no primary key is defined, no special effort will be made to ensure uniqueness. Also, this
invoker can only add new records to the table as there would be no way to identify already
existing records to update.

### storage strategy
One can configure what should be done when a conflicting primary key is used. The strategies
are "insert", "update" or "upsert". The first (insert) means: a record with that primary key
should not yet exist and generate an error if it does. The second (update) means: a record 
with that key should already exist and the new values overwrite already existing values. 
This strategy would generate an error if such record does not yet exist. The final strategy
(upsert) means that, if a record with the same primary key already exists, the values are
updated. If not, a new record is created.

When an update happens (so a record already exists with the same primary key), one can suffice
with only sending the columns that need to be updated - irrespective if columns have been
defined as `NO NULL`. Only the columns stated will then be updated.

### storage feedback
Feedback on whether the data is stored or is sent back as a dictionary of the following form:

```json
{
  "results": [
    "updated",
    "missing"
  ]
}
```

Which would denote the successful updating of the first record, but an update that could not
be made because the specified primary key did not exist.

The following results can be returned for the different strategies:

| strategy | updated | missing | added |
|----------|---------|---------|-------|
| insert   |         |         | *     |
| update   | *       | *       |       |
| upsert   | *       |         | *     |

## Run SQL Query
For generic SQL queries, this invoker will pass what-ever query is sent to it, to the SQL
Server. Results are sent back to the client, using the same pagination logic as specified
above.