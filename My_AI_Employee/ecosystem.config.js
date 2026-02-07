module.exports = {
  apps: [{
    name: 'orchestrator',
    script: './orchestrator/orchestrator.py',
    interpreter: 'python',
    watch: false,
    max_restarts: 5,
    restart_delay: 5000,
    error_file: './logs/orchestrator-err.log',
    out_file: './logs/orchestrator-out.log',
    log_file: './logs/orchestrator.log',
    time: true,
    env: {
      NODE_ENV: 'development',
      PYTHONPATH: './'
    },
    env_production: {
      NODE_ENV: 'production'
    }
  }, {
    name: 'email-mcp',
    script: './mcp_servers/email_mcp.py',
    interpreter: 'python',
    watch: false,
    max_restarts: 5,
    restart_delay: 5000,
    error_file: './logs/email-mcp-err.log',
    out_file: './logs/email-mcp-out.log',
    log_file: './logs/email-mcp.log',
    time: true,
    env: {
      NODE_ENV: 'development',
      PYTHONPATH: './'
    },
    env_production: {
      NODE_ENV: 'production'
    }
  }, {
    name: 'linkedin-mcp',
    script: './mcp_servers/linkedin_mcp.py',
    interpreter: 'python',
    watch: false,
    max_restarts: 5,
    restart_delay: 5000,
    error_file: './logs/linkedin-mcp-err.log',
    out_file: './logs/linkedin-mcp-out.log',
    log_file: './logs/linkedin-mcp.log',
    time: true,
    env: {
      NODE_ENV: 'development',
      PYTHONPATH: './'
    },
    env_production: {
      NODE_ENV: 'production'
    }
  }, {
    name: 'browser-mcp',
    script: './mcp_servers/browser_mcp.py',
    interpreter: 'python',
    watch: false,
    max_restarts: 5,
    restart_delay: 5000,
    error_file: './logs/browser-mcp-err.log',
    out_file: './logs/browser-mcp-out.log',
    log_file: './logs/browser-mcp.log',
    time: true,
    env: {
      NODE_ENV: 'development',
      PYTHONPATH: './'
    },
    env_production: {
      NODE_ENV: 'production'
    }
  }, {
    name: 'watchers',
    script: './watchers/multi_watcher_runner.py',
    interpreter: 'python',
    watch: false,
    max_restarts: 5,
    restart_delay: 5000,
    error_file: './logs/watchers-err.log',
    out_file: './logs/watchers-out.log',
    log_file: './logs/watchers.log',
    time: true,
    env: {
      NODE_ENV: 'development',
      PYTHONPATH: './'
    },
    env_production: {
      NODE_ENV: 'production'
    }
  }]
};