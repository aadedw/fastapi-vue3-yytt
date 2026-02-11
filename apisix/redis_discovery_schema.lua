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

local schema = {
    type = "object",
    properties = {
        host = {
            type = "string",
            description = "Redis host address",
            default = "127.0.0.1"
        },
        port = {
            type = "integer",
            description = "Redis port",
            default = 6379,
            minimum = 1,
            maximum = 65535
        },
        password = {
            type = "string",
            description = "Redis password",
            default = ""
        },
        db = {
            type = "integer",
            description = "Redis database",
            default = 0,
            minimum = 0,
            maximum = 15
        },
        timeout = {
            type = "integer",
            description = "Redis connect timeout",
            default = 1000,
            minimum = 100,
            maximum = 60000
        },
        keepalive = {
            type = "integer",
            description = "Redis keepalive timeout",
            default = 60000,
            minimum = 1000,
            maximum = 3600000
        },
        pool_size = {
            type = "integer",
            description = "Redis connection pool size",
            default = 10,
            minimum = 1,
            maximum = 1000
        },
        prefix = {
            type = "string",
            description = "Redis key prefix",
            default = "apisix:"
        }
    },
    additionalProperties = false
}

return schema
