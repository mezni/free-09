-- Password is supplied by psql variable substitution.
-- Never put a real password in this file.

SELECT format(
    'ALTER ROLE insurance_bi_reader PASSWORD %L',
    :'bi_password'
)
\gexec
