#!/bin/bash

# 4rchive Publishing Script
# This script helps you publish 4rchive to various Git platforms
# and push changes to existing repositories

set -e

echo "🚀 4rchive Publishing Script"
echo "============================"
echo ""

# Check if git is available
if ! command -v git &> /dev/null; then
    echo "❌ Error: Git is required but not installed."
    exit 1
fi

# Check if we're in a git repository
if ! git rev-parse --git-dir > /dev/null 2>&1; then
    echo "❌ Error: Not in a git repository."
    echo "Please run 'git init' first."
    exit 1
fi

echo "📋 Current repository status:"
git status --porcelain
echo ""

# Check if remote already exists
if git remote get-url origin > /dev/null 2>&1; then
    echo "🔗 Remote 'origin' already exists:"
    git remote get-url origin
    echo ""
    echo "🎯 Available actions:"
    echo "1. Push changes to existing remote"
    echo "2. Set up new remote (will replace existing)"
    echo "3. Change remote URL"
    echo ""
    read -p "Choose action (1-3): " action_choice
    
    case $action_choice in
        1)
            echo ""
            echo "📤 Pushing changes to existing remote..."
            echo "Note: You may be prompted for credentials."
            echo ""
            
            # Commit any pending changes
            if ! git diff-index --quiet HEAD --; then
                echo "📝 Committing pending changes..."
                git add .
                git commit -m "Update 4rchive - $(date '+%Y-%m-%d %H:%M')"
            fi
            
            if git push origin main; then
                echo ""
                echo "🎉 Success! Changes pushed to remote."
                echo "🔗 Repository: $(git remote get-url origin)"
            else
                echo ""
                echo "❌ Push failed. Please check:"
                echo "1. Repository exists and you have write access"
                echo "2. Your credentials are correct"
                echo "3. No conflicts with remote changes"
                echo ""
                echo "💡 Try manually: git push origin main"
            fi
            exit 0
            ;;
        2)
            echo ""
            echo "⚠️ This will replace the existing remote."
            read -p "Continue? (y/N): " confirm
            if [[ $confirm != [yY] ]]; then
                echo "❌ Cancelled."
                exit 1
            fi
            git remote remove origin
            ;;
        3)
            echo ""
            read -p "Enter new remote URL: " new_url
            git remote set-url origin "$new_url"
            echo "✅ Remote URL updated to: $new_url"
            echo ""
            echo "📤 Pushing changes..."
            if git push origin main; then
                echo "🎉 Success! Changes pushed."
            else
                echo "❌ Push failed. Try: git push origin main"
            fi
            exit 0
            ;;
        *)
            echo "❌ Invalid choice. Exiting."
            exit 1
            ;;
    esac
fi

echo "🎯 Publishing Options:"
echo "1. GitHub (recommended)"
echo "2. GitLab"
echo "3. Bitbucket"
echo "4. Codeberg"
echo "5. Custom remote"
echo "6. Quick push (if remote already configured)"
echo ""

read -p "Choose an option (1-6): " choice

case $choice in
    1)
        echo ""
        echo "📝 GitHub Setup Instructions:"
        echo "1. Go to https://github.com/new"
        echo "2. Repository name: 4rchive"
        echo "3. Description: Modern Unarchiver - Beautiful, fast, and accessible archive management"
        echo "4. Make it Public or Private"
        echo "5. Don't initialize with README (we already have one)"
        echo "6. Click 'Create repository'"
        echo ""
        read -p "Enter your GitHub username: " github_user
        read -p "Enter repository name (default: 4rchive): " repo_name
        repo_name=${repo_name:-4rchive}
        
        echo ""
        echo "🔗 Adding GitHub remote..."
        git remote add origin "https://github.com/$github_user/$repo_name.git"
        git branch -M main
        echo "✅ GitHub remote added!"
        ;;
        
    2)
        echo ""
        read -p "Enter your GitLab username: " gitlab_user
        read -p "Enter repository name (default: 4rchive): " repo_name
        repo_name=${repo_name:-4rchive}
        
        echo ""
        echo "🔗 Adding GitLab remote..."
        git remote add origin "https://gitlab.com/$gitlab_user/$repo_name.git"
        git branch -M main
        echo "✅ GitLab remote added!"
        ;;
        
    3)
        echo ""
        read -p "Enter your Bitbucket username: " bitbucket_user
        read -p "Enter repository name (default: 4rchive): " repo_name
        repo_name=${repo_name:-4rchive}
        
        echo ""
        echo "🔗 Adding Bitbucket remote..."
        git remote add origin "https://bitbucket.org/$bitbucket_user/$repo_name.git"
        git branch -M main
        echo "✅ Bitbucket remote added!"
        ;;
        
    4)
        echo ""
        read -p "Enter your Codeberg username: " codeberg_user
        read -p "Enter repository name (default: 4rchive): " repo_name
        repo_name=${repo_name:-4rchive}
        
        echo ""
        echo "🔗 Adding Codeberg remote..."
        git remote add origin "https://codeberg.org/$codeberg_user/$repo_name.git"
        git branch -M main
        echo "✅ Codeberg remote added!"
        ;;
        
    5)
        echo ""
        read -p "Enter custom remote URL: " custom_url
        
        echo ""
        echo "🔗 Adding custom remote..."
        git remote add origin "$custom_url"
        git branch -M main
        echo "✅ Custom remote added!"
        ;;
        
             6)
             echo ""
             echo "📤 Quick push to existing remote..."
             
             # Check if remote exists
             if ! git remote get-url origin > /dev/null 2>&1; then
                 echo "❌ No remote 'origin' configured."
                 echo "Please set up a remote first using options 1-5."
                 exit 1
             fi
             
             echo "🔗 Remote: $(git remote get-url origin)"
             echo ""
             
             # Commit any pending changes
             if ! git diff-index --quiet HEAD --; then
                 echo "📝 Committing pending changes..."
                 git add .
                 git commit -m "Update 4rchive - $(date '+%Y-%m-%d %H:%M')"
             fi
             
             if git push origin main; then
                 echo ""
                 echo "🎉 Success! Changes pushed to remote."
                 echo "🔗 Repository: $(git remote get-url origin)"
             else
                 echo ""
                 echo "❌ Push failed. Please check:"
                 echo "1. Repository exists and you have write access"
                 echo "2. Your credentials are correct"
                 echo "3. No conflicts with remote changes"
                 echo ""
                 echo "💡 Try manually: git push origin main"
             fi
             exit 0
             ;;
         *)
             echo "❌ Invalid option. Exiting."
             exit 1
             ;;
esac

echo ""
echo "📤 Pushing to remote repository..."
echo "Note: You may be prompted for credentials."
echo ""

# Push to remote
if git push -u origin main; then
    echo ""
    echo "🎉 Success! 4rchive has been published!"
    echo ""
    echo "📋 Next steps:"
    echo "1. Visit your repository URL to verify"
    echo "2. Add a description and topics"
    echo "3. Share with the community!"
    echo ""
    echo "🔗 Repository URL:"
    git remote get-url origin
    echo ""
    echo "📖 Installation instructions for others:"
    echo "git clone $(git remote get-url origin)"
    echo "cd 4rchive"
    echo "./install.sh"
    echo ""
else
    echo ""
    echo "❌ Push failed. Please check:"
    echo "1. Repository exists on the platform"
    echo "2. You have write permissions"
    echo "3. Your credentials are correct"
    echo ""
    echo "💡 You can try manually:"
    echo "git push -u origin main"
fi
