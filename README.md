# 医院门诊管理系统

## 技术栈

- **Frontend**: Vue 3 + Vite + TypeScript + Element Plus
- **Backend**: Python + Django + Django REST Framework
- **Database**: MySQL 8.0

## 启动指南 (How to Run)

### 前端启动
```bash
cd frontend
npm install
npm run dev
```

### 后端启动
```bash
cd backend
mvn clean install
mvn spring-boot:run
# 若使用原生 Python 环境：
# pip install -r requirements.txt
# python manage.py runserver
```

## 服务地址 (Services)

| 服务        | 地址                       |
| ----------- | -------------------------- |
| Frontend    | http://localhost:3000      |
| Backend API | http://localhost:8000/api/ |
| Database    | localhost:3306             |

## 数据库配置

- **数据库名**: hosp
- **用户名**: root
- **密码**: 100516

## 功能模块

### 1. 患者挂号登记

- 新患者快速登记（姓名、性别、年龄、电话）
- 历史患者检索与一键挂号
- 自动生成病历号和就诊号
- 实时待诊队列展示

### 2. 医生工作站

- 诊间队列看板（待诊/诊中状态管理）
- 叫号功能
- 结构化电子病历录入（主诉、现病史、体检、诊断）
- ICD-10 诊断编码搜索
- 科室常用诊断模板
- 处方开具（药品库存关联、自动计价）
- 处方打印（含条形码）
- 检查检验申请
- 治疗处置记录

### 3. 收费管理

- 扫码/输入单号快速查询待缴费项目
- 自动汇总药品、检查、治疗费用
- 多种支付方式（现金/微信/支付宝/银行卡/医保）
- 收据打印
- 日结报表统计

### 4. 药房管理

- 待发药处方列表
- 发药核销与库存扣减
- 药品库存管理
- 库存预警（上下限）
- 库存盘点与调整记录

## 演示数据

系统启动时自动填充演示数据：

- 8 个科室
- 15 种常用药品
- 12 种检查项目
- 8 种治疗项目
- 15 个 ICD-10 诊断编码
- 2 个诊断模板
- 5 个演示患者

## 项目结构

```
723/
├── backend/
│   ├── apps/
│   │   ├── common/      # 基础字典数据
│   │   ├── patients/    # 患者与挂号
│   │   ├── doctors/     # 医生工作站
│   │   ├── pharmacy/    # 药房管理
│   │   └── billing/     # 收费管理
│   ├── config/          # Django 配置
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── views/       # 页面组件
│   │   ├── api/         # API 接口
│   │   ├── stores/      # Pinia 状态
│   │   └── utils/       # 工具函数
│   └── nginx.conf
```
