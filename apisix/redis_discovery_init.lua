--
-- Licensed to the Apache Software Foundation (ASF) under one or more
-- contributor license agreements.  See the NOTICE file distributed with
-- this work for additional information regarding copyright ownership.
-- The ASF licenses this file to You under the Apache License, Version 2.0
-- (the "License"); you may not use this file except in compliance with
-- the License.  You may obtain a copy of the License at
--
--     http://www.apache.org/licenses/LICENSE-2.0
--
-- Unless required by applicable law or agreed to in writing, software
-- distributed under the License is distributed on an "AS IS" BASIS,
-- WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
-- See the License for the specific language governing permissions and
-- limitations under the License.
--

local require = require
local local_conf = require("apisix.core.config_local").local_conf()
local core = require("apisix.core")
local redis = require("resty.redis")
local json = core.json
local log = core.log
local ngx_timer_every = ngx.timer.every
local ngx_worker_id = ngx.worker.id
local exiting = ngx.worker.exiting
local pcall = pcall
local pairs = pairs
local table = table

local _M = {
    version = 0.1,
}

local all_services = core.table.new(0, 5)
local redis_client
local redis_config
local cache_ttl = 5  -- 缓存有效期（秒）
local last_update_time = 0

local function create_redis_client()
    local red = redis:new()
    red:set_timeout(redis_config.timeout)
    
    local ok, err = red:connect(redis_config.host, redis_config.port)
    if not ok then
        log.error("failed to connect to Redis: ", err)
        return nil
    end
    
    if redis_config.password and redis_config.password ~= "" then
        local ok, err = red:auth(redis_config.password)
        if not ok then
            log.error("failed to authenticate Redis: ", err)
            return nil
        end
    end
    
    if redis_config.db ~= 0 then
        local ok, err = red:select(redis_config.db)
        if not ok then
            log.error("failed to select Redis database: ", err)
            return nil
        end
    end
    
    return red
end

local function update_services_from_redis()
    if exiting() then
        return
    end
    
    local red = redis_client
    if not red then
        red = create_redis_client()
        if not red then
            return
        end
        redis_client = red
    end
    
    local services_key = redis_config.prefix .. "services"
    local services_json, err = red:get(services_key)
    if not services_json then
        log.error("failed to get services from Redis: ", err)
        return
    end
    
    if services_json == ngx.null then
        log.warning("no services found in Redis")
        return
    end
    
    local services, err = json.decode(services_json)
    if not services then
        log.error("failed to decode services from Redis: ", err)
        return
    end
    
    local new_services = core.table.new(0, #services)
    
    for _, service_name in ipairs(services) do
        local service_key = redis_config.prefix .. "service:" .. service_name
        local service_json, err = red:get(service_key)
        if not service_json then
            log.error("failed to get service ", service_name, " from Redis: ", err)
            return
        end
        
        if service_json ~= ngx.null then
            local service_instances, err = json.decode(service_json)
            if not service_instances then
                log.error("failed to decode service ", service_name, " from Redis: ", err)
                return
            end
            
            local nodes = core.table.new(#service_instances, 0)
            for i, instance in ipairs(service_instances) do
                nodes[i] = {
                    host = instance.address,
                    port = instance.port,
                    weight = 1
                }
            end
            
            new_services[service_name] = nodes
        end
    end
    
    all_services = new_services
    last_update_time = ngx.time()
    log.info("updated services from Redis: ", json.delay_encode(new_services, true))
end

function _M.nodes(service_name)
    if not all_services or ngx.time() - last_update_time > cache_ttl then
        update_services_from_redis()
    end
    
    if not all_services then
        log.error("all_services is nil, failed to fetch nodes for: ", service_name)
        return
    end
    
    local resp_list = all_services[service_name]
    if not resp_list then
        log.error("fetch nodes failed by ", service_name)
        return
    end
    
    log.info("process id: ", ngx_worker_id(), ", all_services[", service_name, "] = ",
             json.delay_encode(resp_list, true))
    
    return resp_list
end

function _M.all_nodes()
    if not all_services or ngx.time() - last_update_time > cache_ttl then
        update_services_from_redis()
    end
    
    return all_services
end

function _M.init_worker()
    local discovery_config = local_conf.discovery
    if not discovery_config or not discovery_config.redis then
        log.error("Redis discovery configuration not found")
        return
    end
    
    redis_config = discovery_config.redis
    
    -- 设置默认值
    redis_config.host = redis_config.host or "127.0.0.1"
    redis_config.port = redis_config.port or 6379
    redis_config.password = redis_config.password or ""
    redis_config.db = redis_config.db or 0
    redis_config.timeout = redis_config.timeout or 1000
    redis_config.prefix = redis_config.prefix or "apisix:"
    
    -- 初始化Redis客户端
    redis_client = create_redis_client()
    
    -- 定期从Redis更新服务列表
    ngx_timer_every(cache_ttl, update_services_from_redis)
    
    -- 立即更新一次
    update_services_from_redis()
    
    log.info("Redis service discovery module initialized with config: ", json.delay_encode(redis_config, true))
end

return _M
