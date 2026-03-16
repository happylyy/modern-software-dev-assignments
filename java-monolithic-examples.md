# GitHub 上使用 Java 开发的单体架构示例（5 个）

以下列举了 GitHub 上 5 个具有代表性的、使用 Java 语言开发的单体架构（Monolithic Architecture）项目。

---

## 1. spring-projects/spring-petclinic

- **仓库地址**：[https://github.com/spring-projects/spring-petclinic](https://github.com/spring-projects/spring-petclinic)
- **Stars**：9000+
- **主要技术栈**：Java、Spring Boot、Thymeleaf、Spring Data JPA、H2/MySQL/PostgreSQL、Maven/Gradle
- **架构说明**：
  这是 Spring 官方维护的经典宠物诊所管理系统示例应用，也是最广为人知的 Spring Boot 单体架构参考项目。整个应用以单一可部署 JAR 包的形式运行，采用标准的分层架构（Controller → Service → Repository → Database），前端使用 Thymeleaf 服务端渲染，所有业务逻辑、数据访问与 Web 层均打包在同一个进程中。其简洁性与可读性使其成为学习 Spring Boot 单体应用架构的首选示例。

---

## 2. apache/causeway

- **仓库地址**：[https://github.com/apache/causeway](https://github.com/apache/causeway)
- **Stars**：800+
- **主要技术栈**：Java、Spring Boot、JPA/DataNucleus、REST（Restful Objects）、GraphQL
- **架构说明**：
  Apache Causeway（前身为 Apache Isis）是一个专门用于在 Java / Spring Boot 平台上快速构建领域驱动应用（DDD）或模块化单体（Modular Monolith）的框架。开发者只需编写领域模型（实体、领域服务、视图模型），框架即可自动生成 Web 界面、GraphQL 接口与 RESTful API，所有功能依然部署为单一应用。该框架是构建模块化单体架构的典型代表，展示了如何在单体部署模式下实现良好的模块边界与可维护性。

---

## 3. microservices-patterns/ftgo-monolith

- **仓库地址**：[https://github.com/microservices-patterns/ftgo-monolith](https://github.com/microservices-patterns/ftgo-monolith)
- **主要技术栈**：Java、Spring Boot、Spring Data JPA、MySQL、Gradle
- **架构说明**：
  这是 Chris Richardson 所著《微服务架构设计模式》（*Microservices Patterns*）一书的配套代码仓库，代表了书中用于对比微服务改造前的典型 Java 企业级单体应用——一个外卖点餐平台（FTGO，Food To Go）。该应用将订单管理、餐厅管理、用户认证等所有业务功能整合在同一个 Spring Boot 应用中，是教材级的单体架构经典案例，也是演示"单体到微服务"迁移路径的重要起点。

---

## 4. spring-petclinic/spring-framework-petclinic

- **仓库地址**：[https://github.com/spring-petclinic/spring-framework-petclinic](https://github.com/spring-petclinic/spring-framework-petclinic)
- **Stars**：400+
- **主要技术栈**：Java、Spring MVC、Spring Data JPA、Hibernate、JSP、Maven、Tomcat/Jetty
- **架构说明**：
  这是基于传统 Spring Framework（非 Spring Boot）的宠物诊所应用，使用 JSP 进行视图渲染，配合 Spring MVC、Hibernate 和 Spring Data JPA 构建数据访问层，需要部署到 Tomcat 或 Jetty 等 Servlet 容器中。与 Spring Boot 版本相比，它更贴近经典 Java EE 风格的单体应用架构，展示了在 Spring Boot 出现之前 Java Web 单体应用的典型开发与部署方式，是理解传统 Spring MVC 单体架构演进的重要参考。

---

## 5. Rapter1990/Shopme

- **仓库地址**：[https://github.com/Rapter1990/Shopme](https://github.com/Rapter1990/Shopme)
- **主要技术栈**：Java、Spring Boot、MySQL、Spring Security、OAuth2、Bootstrap、Thymeleaf、JUnit、AWS S3、Maven
- **架构说明**：
  Shopme 是一个功能完整的电商平台单体应用，明确标注了 `monolith-architecture` 标签。项目涵盖用户认证（含 OAuth2 第三方登录）、商品管理、分类管理、订单管理、购物车、文件上传（AWS S3）等典型电商业务模块，全部集成在单一 Spring Boot 应用中对外提供服务。该项目展示了在实际业务场景下，如何以单体架构组织和实现具有一定复杂度的 Java Web 应用，适合作为学习和参考 Spring Boot 单体电商系统的完整示例。

---

## 小结

| # | 仓库 | 主要框架 | 典型场景 |
|---|------|----------|----------|
| 1 | spring-projects/spring-petclinic | Spring Boot + Thymeleaf | 经典 Spring Boot 单体参考应用 |
| 2 | apache/causeway | Spring Boot + DDD | 模块化单体 / 领域驱动快速开发框架 |
| 3 | microservices-patterns/ftgo-monolith | Spring Boot + JPA | 教材配套：微服务改造前的单体基线 |
| 4 | spring-petclinic/spring-framework-petclinic | Spring MVC + Hibernate + JSP | 传统 Java EE 风格单体应用 |
| 5 | Rapter1990/Shopme | Spring Boot + Security + OAuth2 | 功能完整的单体电商系统 |
