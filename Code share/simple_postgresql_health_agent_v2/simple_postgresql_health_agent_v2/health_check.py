from memory import connect

TOOLS = {
 'check_connectivity': 'SELECT current_database() AS database, now() AS server_time',
 'check_version': 'SELECT version(), now()-pg_postmaster_start_time() AS uptime',
 'check_connections': "SELECT count(*) AS total, count(*) FILTER (WHERE state='active') AS active, count(*) FILTER (WHERE state='idle') AS idle, current_setting('max_connections') AS max_connections FROM pg_stat_activity",
 'check_database_size': 'SELECT datname, pg_database_size(datname) AS bytes FROM pg_database WHERE datallowconn ORDER BY bytes DESC LIMIT 20',
 'check_long_running_queries': "SELECT pid, datname, state, now()-query_start AS duration FROM pg_stat_activity WHERE state='active' AND pid<>pg_backend_pid() AND now()-query_start>interval '30 seconds' ORDER BY duration DESC LIMIT 20",
 'check_locks': 'SELECT pid, datname, pg_blocking_pids(pid) AS blockers FROM pg_stat_activity WHERE cardinality(pg_blocking_pids(pid))>0 LIMIT 20',
 'check_replication': 'SELECT application_name,state,sync_state,write_lag,flush_lag,replay_lag FROM pg_stat_replication LIMIT 20',
 'check_cache_hit_ratio': 'SELECT datname, round(100.0*blks_hit/nullif(blks_hit+blks_read,0),2) AS hit_pct FROM pg_stat_database WHERE datname IS NOT NULL LIMIT 20',

}

def run_tool(name):
    try:
        with connect('TARGET') as c:
            c.execute('SET TRANSACTION READ ONLY')
            c.execute("SET LOCAL statement_timeout = '5s'")
            rows=c.execute(TOOLS[name]).fetchall()
            return {'tool':name,'rows':rows}
    except Exception as e:
        return {'tool':name,'error':str(e)}

