# Use nginx to serve static files
# Why nginx? It's fast, lightweight, and perfect for static sites
FROM nginx:alpine

# Copy our frontend files to nginx's default folder
COPY . /usr/share/nginx/html

# Expose port 80 (nginx default)
EXPOSE 80

# nginx starts automatically, no CMD needed