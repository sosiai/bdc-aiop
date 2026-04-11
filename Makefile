.PHONY: dev-up dev-down logs help

# 启动开发环境
dev-up:
	docker compose -f deploy/compose.dev.yml up -d

# 停止开发环境
dev-down:
	docker compose -f deploy/compose.dev.yml down

# 查看日志 (使用: make logs s=<service_name>)
logs:
	docker compose -f deploy/compose.dev.yml logs -f $(s)

# 显示帮助
help:
	@echo "Available targets:"
	@echo "  dev-up   - Start development environment"
	@echo "  dev-down - Stop development environment"
	@echo "  logs s=<service> - View logs for a service"
