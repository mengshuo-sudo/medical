# 医院患者病历综合管理系统 完整后端API文档

统一前置规则

1. 请求前缀：/api
2. 鉴权：所有接口（登录除外）请求头携带 Authorization: Bearer {token}
3. 分页通用Query参数：page=1&page\_size=10
4. 统一返回格式

| { "code": 0, "msg": "操作提示", "data": {} } |

code说明：

0=成功，1=业务错误，2=服务异常，401=未登录/Token过期

分页data固定结构

| "data": { "total": 120, "list": \[\], "page": 1, "page\_size": 10 } |

1. 删除全部为逻辑删除 is\_delete=1，无物理DELETE
2. 角色权限：admin全权限；doctor无法删除档案、无法访问日志接口

## 模块1 登录认证 auth

### 1.1 用户登录

- URL：POST /api/auth/login
- 无需Token
- 请求Body

| { "username": "admin", "password": "123456" } |

- 返回data

| { "token": "xxx.jwt.token", "user\_info": { "id": 1, "username": "admin", "real\_name": "系统管理员", "role": "admin", "phone": "13800138000" } } |

- 业务：密码md5比对，生成有效期2小时JWT

### 1.2 退出登录

- URL：POST /api/auth/logout
- 请求头带Token
- 返回data：空对象
- 业务：前端清除token，后端无黑名单（简易版）

## 模块2 患者管理 patient

### 2.1 分页查询患者列表

- URL：GET /api/patient
- Query参数（可选模糊筛选）

name=""&id\_card=""&phone=""&page=1&page\_size=10

- 返回data：分页结构，list为患者数组

### 2.2 获取患者详情（含病史）

- URL：GET /api/patient/{id}
- 返回data

| { "patient": {}, "history": {} } |

### 2.3 新增患者

- URL：POST /api/patient
- Body

| { "name": "张三", "age": 28, "gender": "男", "id\_card": "3701xxxx1234567890", "phone": "13900139000", "address": "山东省济南市XX区XX街道" } |

- 校验：身份证/手机号唯一索引，格式正则校验

### 2.4 修改患者基础信息

- URL：PUT /api/patient/{id}
- Body同新增，不可修改id

### 2.5 逻辑删除患者

- URL：DELETE /api/patient/{id}
- 业务校验：若存在病历/账单/检验记录，返回code=1禁止删除

### 2.6 新增/修改患者病史

- URL：POST /api/patient/history
- Body

| { "patient\_id": 1, "allergy": "青霉素过敏", "past\_illness": "高血压、慢性胃炎" } |

### 2.7 导出患者Excel档案

- URL：GET /api/patient/export
- Query：筛选条件同列表接口
- 返回：二进制Excel流

## 模块3 医生&排班 doctor / schedule

### 3.1 查询医生列表

- URL：GET /api/doctor
- Query：real\_name=""&department=""&title=""

### 3.2 新增医生

- URL：POST /api/doctor
- Body

| { "real\_name": "李医生", "department": "内科", "title": "副主任医师", "phone": "13600136000", "work\_year": 10 } |

### 3.3 修改医生

- URL：PUT /api/doctor/{id}

### 3.4 删除医生

- URL：DELETE /api/doctor/{id}
- 权限：仅admin可调用，doctor访问返回401无权限

### 3.5 查询医生排班

- URL：GET /api/schedule
- Query：doctor\_id=""&duty\_date=""&department=""

### 3.6 新增排班

- URL：POST /api/schedule
- Body

| { "doctor\_id": 1, "duty\_date": "2026-06-22", "duty\_period": "上午", "room": "内科1诊室" } |

- 业务校验：同一医生同一天同时段不可重复排班

### 3.7 修改排班

- URL：PUT /api/schedule/{id}

### 3.8 取消排班（逻辑删除）

- URL：DELETE /api/schedule/{id}

## 模块4 病历管理 medical\_record

### 4.1 分页查询病历

- URL：GET /api/medical
- Query：patient\_name=""&doctor\_id=""&visit\_date=""

### 4.2 获取单条病历详情

- URL：GET /api/medical/{id}

### 4.3 新建就诊病历

- URL：POST /api/medical
- Body

| { "patient\_id": 1, "doctor\_id": 1, "main\_complaint": "反复咳嗽3天", "diagnosis": "上呼吸道感染", "treatment\_plan": "口服消炎药，多饮水", "doctor\_advice": "忌辛辣，3日后复诊", "visit\_date": "2026-06-22" } |

- 事务：新建病历同步生成空白账单，任一异常整体回滚

### 4.4 修改病历（复诊更新）

- URL：PUT /api/medical/{id}

### 4.5 获取病历打印数据

- URL：GET /api/medical/print/{id}
- 返回纯净打印JSON，无操作权限字段

## 模块5 检验记录 check\_record

### 5.1 查询检验记录

- URL：GET /api/check
- Query：medical\_id=""&check\_time=""

### 5.2 新增检验项目

- URL：POST /api/check
- Body

| { "medical\_id": 1, "check\_item": "血常规", "result": "白细胞偏高", "check\_doctor": "王检验师", "check\_time": "2026-06-22 10:30:00" } |

### 5.3 修改检验结果

- URL：PUT /api/check/{id}

### 5.4 获取检验报告数据

- URL：GET /api/check/report/{id}

### 5.5 导出单病历检验Excel

- URL：GET /api/check/export/{medical\_id}
- 返回二进制文件流

## 模块6 费用账单 bill

### 6.1 查询账单列表

- URL：GET /api/bill
- Query：patient\_name=""&status=""&pay\_time=""

status可选：未结算 / 已结算

### 6.2 新建账单

- URL：POST /api/bill
- Body

| { "patient\_id": 1, "medical\_id": 1, "register\_fee": 15.00, "check\_fee": 80.00, "medicine\_fee": 42.50, "treat\_fee": 0 } |

- 后端自动计算 total\_money = 四项费用总和，存入数据库

### 6.3 账单结算操作

- URL：PUT /api/bill/{id}/pay
- Body

| { "status": "已结算", "pay\_time": "2026-06-22 11:20:00" } |

### 6.4 营收统计（日/月）

- URL：GET /api/bill/stat
- Query：type=month 可选 day/month

### 6.5 导出收费报表Excel

- URL：GET /api/bill/export

## 模块7 统计图表 stat

### 7.1 月度就诊人数统计

- URL：GET /api/stat/visit
- 返回图表x轴月份、y轴就诊数量数组

### 7.2 各科室营收统计

- URL：GET /api/stat/department\_income
- 返回科室名称、对应营收金额数组

## 模块8 系统操作日志 operation\_log

### 8.1 分页查询操作日志

- URL：GET /api/log
- Query：user\_id=""&operate\_type=""&operate\_time=""
- 权限：仅admin可访问，doctor调用返回401
- 日志仅查询，无新增/修改/删除接口（自动由Service层插入）

# 二、补充自动内部接口（无前端调用，后端内部执行）

Service层内部封装执行：

1. 新增/修改/删除操作时，自动插入operation\_log表：

user\_id（当前登录人id）、operate\_type、操作内容、操作IP、操作时间

1. 无需前端调用，属于后端内部逻辑

# 三、核对

1. 登录、患者、医生排班、病历、检验、账单、统计、日志 全部接口覆盖
2. 包含所有导出、打印、结算、统计图表接口
3. 包含权限拦截、事务、数据校验、逻辑删除对应接口业务规则
4. 补齐原文档缺失的 请求体、返回体、校验规则、事务说明
5. 区分管理员/医生接口访问权限控制逻辑

# 四、开发使用提示

1. 所有新增/修改接口入参由Pydantic校验（身份证、手机号、金额、日期）；
2. 涉及多表操作（病历+账单）全部添加事务回滚；
3. 删除接口统一逻辑删除，附带关联数据校验；
4. 文件导出接口统一返回二进制流，配合前端通用导出组件。
